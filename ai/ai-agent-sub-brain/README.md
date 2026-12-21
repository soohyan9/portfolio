# AI Agent Sub-Brain
## 1. Project Overview
로컬 AI를 활용해 PDF 자료를 자동으로 분석하고 개인 지식으로 축적하는 서브브레인 시스템입니다.
Python Agent와 Ollama 기반 Qwen 3.5:4B 모델을 연동하여 PDF 자동 감지, 텍스트 추출, AI 분석 및 Markdown 저장 과정을 자동화했습니다. 생성된 노트는 Obsidian에서 확인할 수 있으며, 사람이 검토하고 승인한 자료는 팀 공유 폴더로 전달하도록 구성했습니다.

## 2. Key Features
- **PDF 자동 감지 및 텍스트 추출**: `watchdog`와 `pypdf`를 활용한 문서 처리
- **로컬 AI 분석**: Ollama와 Qwen 3.5:4B를 활용한 주제·요약·태그 생성
- **Markdown 자동 저장**: 분석 결과를 Obsidian에서 확인
- **중복 처리 방지**: SHA256 기반 동일 문서 재처리 방지
- **처리 기록 관리**: JSON, CSV 및 텍스트 로그 저장
- **검토 기반 팀 공유**: 승인된 자료는 팀 공유 폴더로 자동 복사

## 3. System Workflow
```
PDF 수집 및 자동 감지
   ↓
텍스트 추출 및 중복 확인
   ↓
Qwen 3.5:4B 문서 분석
   ↓
Markdown 저장 및 Obsidian 검토
   ↓
승인 후 팀 공유 폴더로 복사
```

## 4. Tech Stack

| 기술                       | 활용             |
| ------------------------ | -------------- |
| Python                   | 자동화 및 문서 처리    |
| Ollama                   | 로컬 AI 모델 실행    |
| Qwen 3.5:4B              | 문서 분석          |
| watchdog                 | 파일 자동 감지       |
| pypdf                    | PDF 텍스트 추출     |
| requests                 | Ollama API 통신  |
| hashlib                  | SHA256 중복 확인   |
| Obsidian                 | Markdown 지식 관리 |
| Google Drive for desktop | 승인 자료 공유 및 동기화 |

## 5. Installation & Execution
### 5-1. Requirements
- Windows
- Python
- Ollama

### 5-2. Install AI Model
```powershell
ollama pull qwen3.5:4b
```

### 5-3. Create Virtual Environment
```powershell
# 가상환경 생성
py -3 -m venv .venv
# PowerShell 실행 정책 우회
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
# 가상환경 활성화
.\.venv\Scripts\Activate.ps1
```

### 5-4. Install Dependencies
```powershell
pip install -r requirements.txt
```
`requirements.txt`
```
watchdog
requests
pypdf
```

### 5-5. Run Agent
```powershell
python .\scripts\personal_agent.py
```
실행 후 `00_수집함` 폴더에 PDF를 넣으면 자동으로 분석되며, 결과는 `01_AI정리결과`에 Markdown 파일로 저장됩니다.

## 6. Limitations & Future Improvements

| 구분        | 개선 방향              |
| --------- | ------------------ |
| 주제별 자동 분류 | AI 분석 결과 기반 폴더 분류  |
| OCR       | 이미지 기반 PDF 텍스트 인식  |
| 긴 문서 처리   | 컨텍스트 한도를 고려한 문서 분할 |
| 자동 실행     | Windows 작업 스케줄러 연동 |

## 7. Project Structure
```
ai-agent-sub-brain/
├── README.md
├── requirements.txt
├── src/
│   └── personal_agent.py
└── docs/
    ├── report.pdf
    └── slides.pdf
```
