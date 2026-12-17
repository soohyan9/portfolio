import csv
import hashlib
import html
import json
import logging
import re
import shutil
import threading
import time
import unicodedata
from datetime import datetime
from pathlib import Path

import requests
from pypdf import PdfReader
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer


# ============================================================
# 1. 기본 설정
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INBOX_DIR = BASE_DIR / "00_수집함"
OUTPUT_DIR = BASE_DIR / "01_AI정리결과"
APPROVAL_DIR = BASE_DIR / "03_팀공유승인"
RECORD_DIR = BASE_DIR / "99_처리기록"

# 팀 공유 드라이브 대상 폴더
TEAM_SHARED_DIR = Path(
    r"G:\.shortcut-targets-by-id\1WC4lnKeYWOBTcxTsEwhRhdK6MBwWc58v\팀_서브브레인\00_공유자료함"
)

PROCESSED_FILE = RECORD_DIR / "processed.json"
LOG_FILE = RECORD_DIR / "processing_log.csv"
LOG_TEXT_FILE = RECORD_DIR / "agent.log"

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "qwen3.5:4b"

NUM_CTX = 8192
NUM_PREDICT = 1500

# PDF 파일 복사 완료 확인 설정
STABLE_CHECK_INTERVAL = 1
STABLE_CHECK_COUNT = 3
MAX_WAIT_SECONDS = 60


# ============================================================
# 2. 폴더 생성 및 로그 설정
# ============================================================

INBOX_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
APPROVAL_DIR.mkdir(parents=True, exist_ok=True)
RECORD_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_TEXT_FILE, encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

processing_lock = threading.Lock()
processing_hashes = set()
sharing_lock = threading.Lock()


# ============================================================
# 3. 처리 기록 불러오기 및 저장
# ============================================================

def load_processed_data():
    if not PROCESSED_FILE.exists():
        return {}

    try:
        with open(PROCESSED_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        if isinstance(data, dict):
            return data

        return {}

    except Exception as e:
        logger.error(f"처리 기록 불러오기 실패: {e}")
        raise RuntimeError(
            "processed.json을 읽을 수 없습니다. "
            "기록 파일을 확인해야 합니다."
        )


def save_processed_data(data):
    temp_file = PROCESSED_FILE.with_suffix(".tmp")

    with open(temp_file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    temp_file.replace(PROCESSED_FILE)


def is_already_processed(file_hash):
    data = load_processed_data()
    return file_hash in data


# ============================================================
# 4. CSV 처리 기록
# ============================================================

def write_csv_log(
    filename,
    file_hash,
    status,
    message="",
    output_path=""
):
    file_exists = LOG_FILE.exists()

    with open(
        LOG_FILE,
        "a",
        newline="",
        encoding="utf-8-sig"
    ) as f:

        writer = csv.writer(f)

        if not file_exists:
            writer.writerow([
                "처리시간",
                "파일명",
                "SHA256",
                "상태",
                "메시지",
                "결과파일"
            ])

        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            filename,
            file_hash,
            status,
            message,
            str(output_path)
        ])


# ============================================================
# 5. 파일 안정화 확인
# ============================================================

def wait_until_file_ready(file_path):
    previous_size = -1
    stable_count = 0
    elapsed = 0

    while elapsed < MAX_WAIT_SECONDS:

        if not file_path.exists():
            time.sleep(STABLE_CHECK_INTERVAL)
            elapsed += STABLE_CHECK_INTERVAL
            continue

        try:
            current_size = file_path.stat().st_size

            if current_size > 0 and current_size == previous_size:
                stable_count += 1
            else:
                stable_count = 0

            if stable_count >= STABLE_CHECK_COUNT:
                return True

            previous_size = current_size

        except OSError:
            stable_count = 0

        time.sleep(STABLE_CHECK_INTERVAL)
        elapsed += STABLE_CHECK_INTERVAL

    return False


# ============================================================
# 6. SHA256 해시 계산
# ============================================================

def calculate_sha256(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)

            if not chunk:
                break

            sha256.update(chunk)

    return sha256.hexdigest()


# ============================================================
# 7. PDF 텍스트 추출 및 정리
# ============================================================

def clean_extracted_text(text):
    text = html.unescape(text)
    text = unicodedata.normalize("NFKC", text)

    text = text.replace("\u00a0", " ")
    text = text.replace("\u200b", "")
    text = text.replace("\ufeff", "")
    text = text.replace("\u00ad", "")

    cleaned_lines = []

    for line in text.splitlines():
        line = re.sub(r"[ \t]+", " ", line)
        line = re.sub(r"\s+([,.;:!?])", r"\1", line)
        line = line.strip()

        if line:
            cleaned_lines.append(line)

    return "\n".join(cleaned_lines).strip()


def extract_pdf_text(file_path):
    logger.info(f"PDF 텍스트 추출 시작: {file_path.name}")

    reader = PdfReader(str(file_path))

    page_count = len(reader.pages)
    extracted_pages = []

    for page in reader.pages:
        page_text = page.extract_text() or ""

        if page_text.strip():
            extracted_pages.append(page_text)

    raw_text = "\n\n".join(extracted_pages)
    cleaned_text = clean_extracted_text(raw_text)

    logger.info(f"전체 페이지: {page_count}")
    logger.info(f"텍스트 추출 페이지: {len(extracted_pages)}")
    logger.info(f"추출 텍스트 글자 수: {len(cleaned_text)}")

    if not cleaned_text:
        raise ValueError(
            "PDF에서 텍스트를 추출하지 못했습니다. "
            "스캔 PDF라면 OCR이 필요할 수 있습니다."
        )

    return cleaned_text


# ============================================================
# 8. AI 분석 프롬프트
# ============================================================

def create_prompt(document_text):

    return f"""
너는 개인 지식관리 시스템을 위한 문서 분석 AI다.

제공된 원문을 읽고 다음 세 가지 항목만 작성하라.

1. topics
- 문서의 핵심 주제를 1~3개 작성한다.
- 문서가 실제로 다루는 주제를 간결하게 표현한다.

2. summary
- 문서의 핵심 내용을 이해할 수 있도록 요약한다.
- 핵심 주장, 근거, 방법, 사례, 결론 중 원문에 실제로 존재하는 내용을 포함한다.
- 단순히 문장을 짧게 줄이지 말고 내용의 논리적 흐름이 드러나게 작성한다.
- 원문에 없는 정보나 추측을 추가하지 않는다.
- 지나치게 짧게 작성하지 말고 중요한 내용을 빠뜨리지 않는다.

3. tags
- 문서 검색과 지식 연결에 사용할 키워드를 5~8개 작성한다.
- 핵심 개념과 주제 중심으로 작성한다.
- 서로 의미가 중복되는 태그는 피한다.

중요한 작성 원칙:
- 반드시 제공된 원문을 근거로 작성한다.
- 원문에 없는 내용은 만들어내지 않는다.
- 불필요한 인사말이나 설명을 추가하지 않는다.
- 아래 JSON 형식만 출력한다.

출력 형식:
{{
  "topics": [
    "주제 1",
    "주제 2"
  ],
  "summary": "문서의 핵심 요약",
  "tags": [
    "태그1",
    "태그2",
    "태그3"
  ]
}}

[문서 원문]

{document_text}
"""


# ============================================================
# 9. Ollama AI 분석
# ============================================================

def analyze_document(document_text):
    logger.info(f"Ollama 요청 시작: {MODEL_NAME}")

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "user",
                "content": create_prompt(document_text)
            }
        ],
        "stream": False,
        "format": "json",
        "think": False,
        "options": {
            "temperature": 0.2,
            "num_ctx": NUM_CTX,
            "num_predict": NUM_PREDICT
        }
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=(10, 600)
    )

    response.raise_for_status()

    result = response.json()

    content = result.get("message", {}).get("content", "")

    if not content or not content.strip():
        raise ValueError("Ollama에서 빈 응답이 반환되었습니다.")

    done_reason = result.get("done_reason", "")

    if done_reason == "length":
        raise ValueError(
            "AI 응답이 출력 토큰 한도에 도달했습니다."
        )

    logger.info(
        f"Ollama 응답 성공: "
        f"eval_count={result.get('eval_count')}, "
        f"prompt_eval_count={result.get('prompt_eval_count')}, "
        f"done_reason={done_reason}"
    )

    try:
        analysis = json.loads(content)

    except json.JSONDecodeError as e:
        raise ValueError(
            f"AI 응답 JSON 파싱 실패: {e}"
        )

    return normalize_result(analysis)


# ============================================================
# 10. AI 결과 정리
# ============================================================

def normalize_result(data):

    topics = data.get("topics", [])
    summary = data.get("summary", "")
    tags = data.get("tags", [])

    if isinstance(topics, str):
        topics = [topics]

    if isinstance(tags, str):
        tags = [tags]

    if not isinstance(topics, list):
        topics = []

    if not isinstance(tags, list):
        tags = []

    topics = [
        str(item).strip()
        for item in topics
        if str(item).strip()
    ]

    tags = [
        str(item).strip().lstrip("#")
        for item in tags
        if str(item).strip()
    ]

    summary = str(summary).strip()

    if not topics:
        raise ValueError("AI가 주제를 생성하지 못했습니다.")

    if not summary:
        raise ValueError("AI가 요약을 생성하지 못했습니다.")

    if not tags:
        raise ValueError("AI가 태그를 생성하지 못했습니다.")

    return {
        "topics": topics[:3],
        "summary": summary,
        "tags": tags[:8]
    }


# ============================================================
# 11. Markdown 결과 저장
# ============================================================

def save_markdown(file_path, file_hash, analysis):

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    output_name = (
        f"{file_path.stem}_{file_hash[:8]}.md"
    )

    output_path = OUTPUT_DIR / output_name

    content = f"""---
source: {json.dumps(file_path.name, ensure_ascii=False)}
sha256: "{file_hash}"
created: "{now}"
---

# 주제

{chr(10).join("- " + topic for topic in analysis["topics"])}

# 요약

{analysis["summary"]}

# 태그

{chr(10).join("- " + tag for tag in analysis["tags"])}
"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)

    logger.info(f"Markdown 저장 완료: {output_path.name}")

    return output_path


# ============================================================
# 12. PDF 처리 메인 함수
# ============================================================

def process_pdf(file_path):

    file_path = Path(file_path)

    if not file_path.exists():
        logger.error(f"파일이 존재하지 않습니다: {file_path}")
        return

    if file_path.suffix.lower() != ".pdf":
        return

    logger.info("=" * 60)
    logger.info(f"파일 처리 시작: {file_path.name}")

    if not wait_until_file_ready(file_path):
        logger.error("파일 복사가 완료되지 않았습니다.")

        write_csv_log(
            file_path.name,
            "",
            "FAILED",
            "파일 안정화 시간 초과"
        )
        return

    file_hash = ""

    try:
        file_hash = calculate_sha256(file_path)

        # 같은 해시의 파일이 이미 처리 중인지 확인
        with processing_lock:
            if file_hash in processing_hashes:
                logger.info("동일 파일이 이미 처리 중입니다.")
                return

            processing_hashes.add(file_hash)

        try:
            # SHA256 해시 기반 중복 검사
            if is_already_processed(file_hash):
                logger.info(
                    "이미 처리된 파일입니다. 분석을 건너뜁니다."
                )

                write_csv_log(
                    file_path.name,
                    file_hash,
                    "SKIPPED",
                    "동일한 SHA256 해시가 이미 처리됨"
                )
                return

            # PDF 텍스트 추출
            document_text = extract_pdf_text(file_path)

            # AI 분석
            analysis = analyze_document(document_text)

            # Markdown 저장
            output_path = save_markdown(
                file_path,
                file_hash,
                analysis
            )

            # 처리 기록 저장
            processed_data = load_processed_data()

            processed_data[file_hash] = {
                "filename": file_path.name,
                "processed_at": datetime.now().isoformat(
                    timespec="seconds"
                ),
                "output": str(output_path)
            }

            save_processed_data(processed_data)

            # CSV 로그
            write_csv_log(
                file_path.name,
                file_hash,
                "SUCCESS",
                "주제, 요약, 태그 생성 완료",
                output_path
            )

            logger.info(f"주제 {len(analysis['topics'])}개 생성")
            logger.info(f"태그 {len(analysis['tags'])}개 생성")
            logger.info("파일 처리 완료")

        finally:
            with processing_lock:
                processing_hashes.discard(file_hash)

    except Exception as e:
        logger.exception(f"파일 처리 실패: {e}")

        write_csv_log(
            file_path.name,
            file_hash,
            "FAILED",
            str(e)
        )

    logger.info("=" * 60)


# ============================================================
# 12-1. 팀 공유 승인 PDF 복사 함수 (신규 추가)
# ============================================================

def is_same_file_in_team_dir(file_hash):
    """팀 공유 폴더 내에 동일한 SHA256 해시를 가진 PDF가 이미 있는지 확인한다."""
    for existing_pdf in TEAM_SHARED_DIR.glob("*.pdf"):
        try:
            if existing_pdf.is_file() and calculate_sha256(existing_pdf) == file_hash:
                return existing_pdf
        except OSError:
            continue
    return None


def get_unique_target_path(target_dir, filename):
    """파일명이 중복될 경우 _1, _2 접미사를 붙여 충돌을 방지한다."""
    target_path = target_dir / filename
    if not target_path.exists():
        return target_path

    stem = Path(filename).stem
    suffix = Path(filename).suffix
    counter = 1
    while True:
        candidate = target_dir / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def copy_to_team_shared(file_path):
    """03_팀공유승인에 들어온 PDF를 팀 공유 드라이브(00_공유자료함)로 복사한다."""
    file_path = Path(file_path)

    if not file_path.exists() or file_path.suffix.lower() != ".pdf":
        return

    logger.info("-" * 60)
    logger.info(f"[팀 공유] 승인 파일 감지: {file_path.name}")

    if not wait_until_file_ready(file_path):
        logger.error(f"[팀 공유] 파일 안정화 시간 초과: {file_path.name}")
        write_csv_log(
            file_path.name,
            "",
            "TEAM_SHARE_FAILED",
            "파일 안정화 시간 초과"
        )
        return

    if not TEAM_SHARED_DIR.exists():
        logger.error(
            f"[팀 공유] 대상 공유 드라이브 폴더를 찾을 수 없습니다: {TEAM_SHARED_DIR}"
        )
        write_csv_log(
            file_path.name,
            "",
            "TEAM_SHARE_FAILED",
            "팀 공유 드라이브 경로 접근 불가"
        )
        return

    file_hash = ""
    try:
        with sharing_lock:
            file_hash = calculate_sha256(file_path)

            # 1. 내용(SHA256)이 완전히 같은 파일이 이미 팀 폴더에 있는지 확인
            duplicate_file = is_same_file_in_team_dir(file_hash)
            if duplicate_file:
                logger.info(
                    f"[팀 공유] 이미 동일한 파일이 팀 폴더에 존재합니다 ({duplicate_file.name}). 복사를 건너뜁니다."
                )
                write_csv_log(
                    file_path.name,
                    file_hash,
                    "TEAM_SHARE_SKIPPED",
                    f"팀 폴더에 동일 파일 존재: {duplicate_file.name}",
                    duplicate_file
                )
                return

            # 2. 파일명 충돌 방지 후 복사 실행 (원본은 03_팀공유승인에 보존)
            target_path = get_unique_target_path(TEAM_SHARED_DIR, file_path.name)
            shutil.copy2(file_path, target_path)

            logger.info(f"[팀 공유] 복사 완료: {file_path.name} -> {target_path}")
            write_csv_log(
                file_path.name,
                file_hash,
                "TEAM_SHARED",
                "팀 공유자료함 복사 완료",
                target_path
            )

    except Exception as e:
        logger.exception(f"[팀 공유] 복사 실패: {e}")
        write_csv_log(
            file_path.name,
            file_hash,
            "TEAM_SHARE_FAILED",
            str(e)
        )
    finally:
        logger.info("-" * 60)


# ============================================================
# 13. 프로그램 시작 시 기존 PDF 전체 검사
# ============================================================

def scan_existing_pdfs():
    """
    Agent 실행 시점에 수집함에 이미 들어 있는 PDF를 한 번 검사한다.
    이미 처리한 파일은 SHA256 기록을 확인하여 다시 분석하지 않는다.
    """

    logger.info("=" * 60)
    logger.info("기존 PDF 파일 검사 시작")

    pdf_files = sorted(
        (
            path for path in INBOX_DIR.iterdir()
            if path.is_file() and path.suffix.lower() == ".pdf"
        ),
        key=lambda path: path.name.lower()
    )

    if not pdf_files:
        logger.info("검사할 기존 PDF 파일이 없습니다.")
    else:
        logger.info(f"기존 PDF 파일 {len(pdf_files)}개 발견")

        for pdf_path in pdf_files:
            logger.info(f"시작 시 기존 파일 확인: {pdf_path.name}")
            process_pdf(pdf_path)

    logger.info("기존 PDF 파일 검사 완료")
    logger.info("=" * 60)


def scan_existing_approved_pdfs():
    """Agent 실행 시점에 03_팀공유승인 폴더에 이미 있는 PDF를 검사하여 복사한다."""
    logger.info("-" * 60)
    logger.info("기존 팀 공유 승인 PDF 검사 시작")

    pdf_files = sorted(
        (
            path for path in APPROVAL_DIR.iterdir()
            if path.is_file() and path.suffix.lower() == ".pdf"
        ),
        key=lambda path: path.name.lower()
    )

    if not pdf_files:
        logger.info("검사할 기존 팀 공유 승인 PDF가 없습니다.")
    else:
        logger.info(f"기존 팀 공유 승인 PDF {len(pdf_files)}개 발견")
        for pdf_path in pdf_files:
            copy_to_team_shared(pdf_path)

    logger.info("기존 팀 공유 승인 PDF 검사 완료")
    logger.info("-" * 60)


# ============================================================
# 14. 수집함 및 팀 공유 승인 폴더 자동 감시
# ============================================================

class PDFHandler(FileSystemEventHandler):

    def on_created(self, event):
        if event.is_directory:
            return

        file_path = Path(event.src_path)

        if file_path.suffix.lower() == ".pdf":
            process_pdf(file_path)

    def on_moved(self, event):
        if event.is_directory:
            return

        file_path = Path(event.dest_path)

        if file_path.suffix.lower() == ".pdf":
            process_pdf(file_path)


class TeamApprovalHandler(FileSystemEventHandler):

    def on_created(self, event):
        if event.is_directory:
            return

        file_path = Path(event.src_path)

        if file_path.suffix.lower() == ".pdf":
            copy_to_team_shared(file_path)

    def on_moved(self, event):
        if event.is_directory:
            return

        file_path = Path(event.dest_path)

        if file_path.suffix.lower() == ".pdf":
            copy_to_team_shared(file_path)


# ============================================================
# 15. 프로그램 실행
# ============================================================

def main():

    logger.info("=" * 60)
    logger.info("개인 서브브레인 AI Agent 시작")
    logger.info(f"감시 폴더(개인): {INBOX_DIR}")
    logger.info(f"감시 폴더(승인): {APPROVAL_DIR}")
    logger.info(f"팀 공유 대상: {TEAM_SHARED_DIR}")
    logger.info(f"결과 폴더: {OUTPUT_DIR}")
    logger.info(f"사용 모델: {MODEL_NAME}")
    logger.info("생성 항목: 주제 / 요약 / 태그")
    logger.info("중복 검사: SHA256")
    logger.info("=" * 60)

    observer = Observer()

    observer.schedule(
        PDFHandler(),
        str(INBOX_DIR),
        recursive=False
    )

    observer.schedule(
        TeamApprovalHandler(),
        str(APPROVAL_DIR),
        recursive=False
    )

    # 먼저 감시를 시작한 뒤 기존 파일을 검사한다.
    # 이렇게 해야 검사 도중 새로 들어오는 파일의 이벤트도 놓치지 않는다.
    observer.start()

    try:
        scan_existing_pdfs()
        scan_existing_approved_pdfs()

        # 이후 새로 추가되거나 이동되는 PDF는 watchdog이 감지한다.
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        logger.info("AI Agent 종료 요청")
        observer.stop()

    finally:
        observer.join()

    logger.info("AI Agent 종료 완료")


if __name__ == "__main__":
    main()