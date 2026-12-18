-- =====================================================================
-- 01_ddl_tables.sql
-- team5_db 외부 테이블 정의 (S3 버킷명은 <TEAM5_BUCKET> 변수로 유지)
--
-- 상태 고지
--   * 아래 CREATE 구문 원문은 실행 이력(SQL.csv)에 없습니다. 테이블 존재는 실행 이력으로 확인했습니다.
--     - SHOW TABLES IN team5_db (2026-12-14 19:57:33, SUCCEEDED)
--     - SHOW CREATE TABLE team5_db.l2_station_rebalance_plan (2026-12-14 21:11:49, SUCCEEDED)
--     - SELECT로 조회 성공: l0_bike_rental_history_utf8_v2, l0_bike_stations, l0_weather, l1_bike_rental_history,
--       l1_bike_stations, l1_weather, l2_ml_demand_forecast, l2_ml_metrics, l2_ml_feature_importance, l2_station_rebalance_plan
--   * 건수 검증 쿼리는 team5_db.l0_bike_rental_history(언더스코어 접미사 없음)를 사용했고 성공했습니다.
--     이 테이블의 DDL은 아래 목록에 없으므로 실제 정의를 SHOW CREATE TABLE로 확인해 추가해야 합니다.
--   * 따라서 아래 구문은 복원용 작성본이며, 실제 정의와 다를 수 있습니다. 실행 전 SHOW CREATE TABLE 결과와 대조하세요.
-- =====================================================================

CREATE DATABASE IF NOT EXISTS team5_db
COMMENT 'team5 따릉이 수요 예측 및 재배치 파이프라인';

-- ---------------------------------------------------------------------
-- L0 : 원천 레이어 (s3://<TEAM5_BUCKET>/l0/...)
-- ---------------------------------------------------------------------
CREATE EXTERNAL TABLE IF NOT EXISTS team5_db.l0_bike_rental_history_utf8_v2 (
  `자전거번호` STRING, `대여일시` STRING, `대여 대여소번호` STRING, `대여 대여소명` STRING,
  `대여거치대` STRING, `반납일시` STRING, `반납대여소번호` STRING, `반납대여소명` STRING,
  `반납거치대` STRING, `이용시간(분)` STRING, `이용거리(m)` STRING, `생년` STRING,
  `성별` STRING, `이용자종류` STRING, `대여대여소id` STRING, `반납대여소id` STRING,
  `자전거구분` STRING, `year` STRING
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
WITH SERDEPROPERTIES ('separatorChar' = ',', 'quoteChar' = '"', 'escapeChar' = '\\')
STORED AS TEXTFILE
LOCATION 's3://<TEAM5_BUCKET>/l0/bike_rental_history_utf8_v2/'
TBLPROPERTIES ('skip.header.line.count' = '1');

CREATE EXTERNAL TABLE IF NOT EXISTS team5_db.l0_bike_stations (
  `대여소 번호` STRING, `대여소명` STRING, `자치구` STRING, `상세주소` STRING,
  `위도` STRING, `경도` STRING, `설치시기` STRING, `설치형태_lcd_거치대수` STRING,
  `설치형태_qr_거치대수` STRING, `운영방식` STRING
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
WITH SERDEPROPERTIES ('separatorChar' = ',', 'quoteChar' = '"', 'escapeChar' = '\\')
STORED AS TEXTFILE
LOCATION 's3://<TEAM5_BUCKET>/l0/bike_stations/'
TBLPROPERTIES ('skip.header.line.count' = '1');

CREATE EXTERNAL TABLE IF NOT EXISTS team5_db.l0_weather (
  `지점` STRING, `지점명` STRING, `일시` STRING, `기온(°c)` STRING, `강수량(mm)` STRING,
  `풍속(m/s)` STRING, `습도(%)` STRING, `일조(hr)` STRING, `적설(cm)` STRING, `전운량(10분위)` STRING
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
WITH SERDEPROPERTIES ('separatorChar' = ',', 'quoteChar' = '"', 'escapeChar' = '\\')
STORED AS TEXTFILE
LOCATION 's3://<TEAM5_BUCKET>/l0/weather/'
TBLPROPERTIES ('skip.header.line.count' = '1');

-- ---------------------------------------------------------------------
-- L1 : Glue ETL 정제 레이어 (s3://<TEAM5_BUCKET>/l1/...)
-- ---------------------------------------------------------------------
CREATE EXTERNAL TABLE IF NOT EXISTS team5_db.l1_bike_rental_history (
  base_date STRING, rental_hour STRING, return_date STRING, return_hour STRING,
  rent_station_id STRING, return_station_id STRING, duration_min STRING, distance_m STRING,
  avg_speed_kmh STRING, riding_purpose STRING, user_type STRING, gender STRING,
  age_group STRING, `year` STRING, `month` STRING
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
WITH SERDEPROPERTIES ('separatorChar' = ',', 'quoteChar' = '"', 'escapeChar' = '\\')
STORED AS TEXTFILE
LOCATION 's3://<TEAM5_BUCKET>/l1/bike_rental_history/'
TBLPROPERTIES ('skip.header.line.count' = '1');

CREATE EXTERNAL TABLE IF NOT EXISTS team5_db.l1_bike_stations (
  station_id STRING, station_name STRING, district STRING, latitude STRING,
  longitude STRING, total_racks STRING, station_zone STRING
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
WITH SERDEPROPERTIES ('separatorChar' = ',', 'quoteChar' = '"', 'escapeChar' = '\\')
STORED AS TEXTFILE
LOCATION 's3://<TEAM5_BUCKET>/l1/bike_stations/'
TBLPROPERTIES ('skip.header.line.count' = '1');

CREATE EXTERNAL TABLE IF NOT EXISTS team5_db.l1_weather (
  base_date STRING, base_hour STRING, temp STRING, rainfall STRING, wind_speed STRING,
  humidity STRING, is_rain STRING, weather_grade STRING, `year` STRING
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
WITH SERDEPROPERTIES ('separatorChar' = ',', 'quoteChar' = '"', 'escapeChar' = '\\')
STORED AS TEXTFILE
LOCATION 's3://<TEAM5_BUCKET>/l1/weather/'
TBLPROPERTIES ('skip.header.line.count' = '1');

-- ---------------------------------------------------------------------
-- L2 : ML 및 BI 마트 레이어 (s3://<TEAM5_BUCKET>/l2/...)
-- ---------------------------------------------------------------------
CREATE EXTERNAL TABLE IF NOT EXISTS team5_db.l2_ml_demand_forecast (
  base_date STRING, base_hour STRING, station_id STRING, station_name STRING,
  district STRING, station_zone STRING, actual_count STRING, pred_lgbm STRING,
  pred_baseline STRING, error_lgbm STRING, abs_error_lgbm STRING
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
WITH SERDEPROPERTIES ('separatorChar' = ',', 'quoteChar' = '"', 'escapeChar' = '\\')
STORED AS TEXTFILE
LOCATION 's3://<TEAM5_BUCKET>/l2/ml_demand_forecast/'
TBLPROPERTIES ('skip.header.line.count' = '1');

CREATE EXTERNAL TABLE IF NOT EXISTS team5_db.l2_ml_metrics (
  model STRING, rmse STRING, mae STRING, r2 STRING, train_rows STRING,
  test_rows STRING, test_start STRING, test_end STRING
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
WITH SERDEPROPERTIES ('separatorChar' = ',', 'quoteChar' = '"', 'escapeChar' = '\\')
STORED AS TEXTFILE
LOCATION 's3://<TEAM5_BUCKET>/l2/ml_metrics/'
TBLPROPERTIES ('skip.header.line.count' = '1');

CREATE EXTERNAL TABLE IF NOT EXISTS team5_db.l2_ml_feature_importance (
  feature STRING, importance_pct STRING
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
WITH SERDEPROPERTIES ('separatorChar' = ',', 'quoteChar' = '"', 'escapeChar' = '\\')
STORED AS TEXTFILE
LOCATION 's3://<TEAM5_BUCKET>/l2/ml_feature_importance/'
TBLPROPERTIES ('skip.header.line.count' = '1');

CREATE EXTERNAL TABLE IF NOT EXISTS team5_db.l2_station_rebalance_plan (
  station_id STRING, station_name STRING, district STRING, latitude STRING,
  longitude STRING, station_zone STRING, day_type STRING, target_hour STRING,
  weather_grade STRING, total_racks STRING, pred_rental_count STRING, pred_return_count STRING,
  pred_net_flow STRING, recommended_bikes STRING, adjust_action STRING, adjust_count STRING
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
WITH SERDEPROPERTIES ('separatorChar' = ',', 'quoteChar' = '"', 'escapeChar' = '\\')
STORED AS TEXTFILE
LOCATION 's3://<TEAM5_BUCKET>/l2/station_rebalance_plan/'
TBLPROPERTIES ('skip.header.line.count' = '1');
