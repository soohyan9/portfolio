# S3 Data Structure

```text
s3://team5-big-data/
│
├── l0/                         # 원천 및 초기 전처리 데이터
│   ├── utf8/                   # UTF-8 인코딩 데이터
│   ├── parquet/                # 초기 전처리 데이터 (Parquet, 연·월별 파티션)
│   ├── bike_rental_history/
│   │   ├── year=2016/          # 연도별 파티션
│   │   └── ...
│   ├── weather/
│   └── bike_stations/
│
├── l1/                         # 정제 데이터 (Parquet)
│   ├── bike_rental_history/
│   ├── weather/
│   └── bike_stations/
│
├── l2/                         # 집계 및 분석 데이터 (Parquet)
│   ├── ml_demand_forecast/     # 수요 예측 결과
│   ├── ml_feature_importance/  # 변수 중요도
│   ├── ml_metrics/             # 모델 평가 지표
│   ├── station_hourly_demand/  # 대여소별 시간대별 수요
│   ├── station_rebalance_plan/ # 대여소 재배치 계획
│   └── user_purpose_pattern/   # 사용자 이용 목적 패턴
│
├── quality_reports/            # 데이터 품질 검증 결과 (CSV)
│
└── athena-query-results/       # Athena 쿼리 결과 (CSV)
```
# Data Composition
원천 데이터는 약 **45GB**, 자전거 대여 이력은 약 **2.55억 건**으로 구성되어 있습니다.

| 데이터 구분      | 데이터 구성                                      | 파일 형식       |
| ----------- | ------------------------------------------- | ----------- |
| 자전거 대여 이력   | 2016~2025년, 연도별 10개 폴더, 월별 CSV 12개 (총 120개) | CSV (CP949) |
| 날씨 데이터      | 2016~2025년, 연도별 CSV 10개                     | CSV (UTF-8) |
| 자전거 대여소 데이터 | 전체 대여소 정보 1개 파일                             | CSV (UTF-8) |
