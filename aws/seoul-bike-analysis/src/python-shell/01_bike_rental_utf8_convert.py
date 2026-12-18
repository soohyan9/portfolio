import csv
import os
import tempfile
import boto3

BUCKET = "team5-big-data"
YEARS = range(2016, 2026)
SOURCE_ENCODING = "cp949"
PART_SIZE = 16 * 1024 * 1024  # 16MB

TEST_ONE_FILE = False
# SKIP_2023 = True

s3 = boto3.client("s3")


def upload_file_multipart(local_path: str, target_key: str) -> None:
    upload = s3.create_multipart_upload(
        Bucket=BUCKET,
        Key=target_key,
        ContentType="text/csv; charset=utf-8",
    )
    upload_id = upload["UploadId"]
    parts = []
    part_number = 1

    try:
        with open(local_path, "rb") as f:
            while True:
                data = f.read(PART_SIZE)
                if not data:
                    break
                result = s3.upload_part(
                    Bucket=BUCKET,
                    Key=target_key,
                    UploadId=upload_id,
                    PartNumber=part_number,
                    Body=data,
                )
                parts.append({
                    "PartNumber": part_number,
                    "ETag": result["ETag"],
                })
                part_number += 1

        s3.complete_multipart_upload(
            Bucket=BUCKET,
            Key=target_key,
            UploadId=upload_id,
            MultipartUpload={"Parts": parts},
        )
    except Exception:
        s3.abort_multipart_upload(
            Bucket=BUCKET,
            Key=target_key,
            UploadId=upload_id,
        )
        raise


def convert_object(source_key: str, input_prefix: str, output_prefix: str) -> None:
    relative_key = source_key[len(input_prefix):]
    target_key = output_prefix + relative_key

    print("변환 시작:", source_key)

    with tempfile.NamedTemporaryFile(mode="w+b", delete=False) as raw_tmp:
        raw_path = raw_tmp.name
        response = s3.get_object(Bucket=BUCKET, Key=source_key)
        body = response["Body"]
        try:
            for chunk in body.iter_chunks(chunk_size=8 * 1024 * 1024):
                if chunk:
                    raw_tmp.write(chunk)
        finally:
            body.close()

    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="", delete=False
    ) as clean_tmp:
        clean_path = clean_tmp.name

    try:
        with open(raw_path, "r", encoding=SOURCE_ENCODING, errors="strict", newline="") as fin, \
             open(clean_path, "w", encoding="utf-8", newline="") as fout:
            reader = csv.reader(fin, delimiter=",", quotechar='"')
            writer = csv.writer(
                fout,
                delimiter=",",
                quotechar='"',
                quoting=csv.QUOTE_MINIMAL,
                lineterminator="\n",
            )
            for row in reader:
                writer.writerow(row)

        upload_file_multipart(clean_path, target_key)
        print("변환 완료:", target_key)
    finally:
        for path in (raw_path, clean_path):
            if os.path.exists(path):
                os.remove(path)


def main() -> None:
    total = 0

    for year in YEARS:
        # if SKIP_2023 and year == 2023:
        #     print("2023년은 건너뜁니다.")
        #     continue

        input_prefix = f"l0/bike_rental_history/year={year}/"
        output_prefix = f"l0/bike_rental_history/utf8_v2/year={year}/"

        print("\n================================")
        print(f"{year}년 변환 시작")
        print("입력 경로:", input_prefix)
        print("출력 경로:", output_prefix)
        print("================================")

        paginator = s3.get_paginator("list_objects_v2")
        year_count = 0

        for page in paginator.paginate(Bucket=BUCKET, Prefix=input_prefix):
            for obj in page.get("Contents", []):
                key = obj["Key"]
                if key.endswith("/"):
                    continue

                convert_object(key, input_prefix, output_prefix)
                total += 1
                year_count += 1

                if TEST_ONE_FILE:
                    break
            if TEST_ONE_FILE:
                break

        print(f"{year}년 변환 완료. 파일 수:", year_count)
        if TEST_ONE_FILE:
            break

    print("\n전체 변환 완료. 총 파일 수:", total)


if __name__ == "__main__":
    main()