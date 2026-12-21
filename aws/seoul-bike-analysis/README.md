# Seoul Bike Demand Analysis & Redistribution Dashboard
## Project Overview
서울시 공공자전거(따릉이) 대여·반납 데이터의 시간대별 · 대여소별 이용 패턴을 분석하여 출발지와 도착지 간 비대칭 이동으로 발생하는 자전거 고갈 및 거치대 포화 문제를 파악하고, 선제적 재배치 운영 방안을 도출하는 팀 프로젝트

## Data Overview

| 구분        | 내용                   |
| --------- | -------------------- |
| 데이터 종류    | 대여 이력, 기상 정보, 대여소 정보 |
| 데이터 형식    | CSV                  |
| 데이터 규모    | 약 45GB               |
| 자전거 대여 이력 | 약 2억 5,500만 건        |
| 수집 기간     | 2016년 ~ 2025년        |

## Data Processing Pipeline
##### ① Raw 데이터 수집
- 원본 CSV 파일을 S3에 업로드
##### ② AWS Glue Crawler
- 스키마 탐색 · 테이블 생성 · Glue Data Catalog 등록
##### ③ Athena 데이터 정제
- 데이터 표준화, 이상치 필터링, 파생변수 생성
##### ④ Athena(CTAS) 데이터 집계
- 정제 데이터 기반 날짜별·대여소별 이용량 등 집계
##### ⑤ 머신러닝 수행
- 집계 데이터 기반 예측 데이터 도출
##### ⑥ QuickSight 데이터 시각화
- 집계 · 예측 데이터로 대시보드 구현

## My Contributions
참여 단계: ① Raw 데이터 수집 · ② AWS Glue Crawler · ⑥ QuickSight 데이터 시각화

## Repository Structure
> 파일명 앞의 숫자(`01_`, `02_`, `03_`)는 위 Data Processing Pipeline의 단계 번호를 의미합니다.
```
seoul-bike-analysis/
├── README.md
├── data/
│   ├── weather/
│   │   ├── weather_2016.csv
│   │   ├── ...
│   │   └── weather_2025.csv
│   ├── rental_history/
│   │   └── README.md                # 원본 데이터 출처 및 다운로드 안내
│   └── rental_station.csv

│
├── src/
│   ├── pyspark/
│   │   ├── 02_bike_rental_to_parquet.py
│   │   └── 02_bike_stations_to_parquet.py
│   └── python-shell/
│       └── 01_bike_rental_utf8_convert.py
│
├── sql/
│   ├── my/                          # 본인 작성
│   │   ├── 02_encoding_validation.sql
│   │   └── 02_delimiter_validation.sql
│   └── team/                        # 팀원 작성
│
├── architecture/
│   ├── README.md                    # S3 버킷·레이어 구조
│   └── l1_l2_erd.pdf
│
└── docs/
    ├── 02_crawler_report.pdf   
    ├── 02_crawler_rerun_report.pdf
    ├── final_presentation.pdf
    └── visualizations/
        └── demand_forecast_analysis.pdf
```
