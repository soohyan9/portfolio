-- =====================================================================
-- [SQL.csv 검토] 실행 이력에 team5 L0→L1 정제 쿼리(CTAS/INSERT)가 없습니다.
--   따라서 이 파일의 로직은 기존 작성본을 그대로 유지하며, 실행 검증되지 않은 상태입니다.
--   자리표시자(riding_purpose, weather_grade, station_zone)도 SQL.csv에 규칙이 없어 복원하지 않았습니다.
-- 02_l1_etl_transform.sql
-- L0 → L1 정제 및 파생변수 산출 (원래 AWS Glue ETL 단계를 Athena CTAS로 재현)
-- 실행 순서: 01_ddl_tables.sql 이후
-- 입력 : team5_db.l0_bike_rental_history_utf8_v2, team5_db.l0_bike_stations, team5_db.l0_weather
-- 출력 : team5_db.l1_bike_rental_history_rebuilt, team5_db.l1_bike_stations_rebuilt, team5_db.l1_weather_rebuilt
--
-- 검증 상태 표기
--   [확인됨: 발표자료 p.8] riding_purpose(20분·2,000m), 이상치 필터(1~180분, 거리 > 0), age_group 구간화
--   [검증됨]    샘플 CSV 전수 대조 완료 (avg_speed_kmh 1,000/1,000행, is_rain 500/500행,
--               station_id 5자리 패딩 1,000/1,000행, station_name 공백 제거)
--   [추정]      규칙이 샘플과 맞는지 일부만 확인 (age_group, gender, user_type)
--   [자리표시자] 원본 규칙이 없음 (weather_grade, station_zone). 발표자료 p.8에는 권역·기상 등급 기준이 없음
-- =====================================================================

-- ---------------------------------------------------------------------
-- 2-1. 대여 이력 정제 : team5_db.l1_bike_rental_history_rebuilt
-- ---------------------------------------------------------------------
CREATE TABLE team5_db.l1_bike_rental_history_rebuilt
WITH (format = 'PARQUET', external_location = 's3://<TEAM5_BUCKET>/l1_rebuilt/bike_rental_history/') AS
WITH base AS (
  SELECT
    date_parse(trim(`대여일시`), '%Y-%m-%d %H:%i:%s')    AS rent_ts,
    date_parse(trim(`반납일시`), '%Y-%m-%d %H:%i:%s')    AS return_ts,
    -- [검증됨] 대여소 번호 5자리 0패딩 (예: '512' -> '00512')
    lpad(trim(`대여 대여소번호`), 5, '0')                 AS rent_station_id,
    lpad(trim(`반납대여소번호`), 5, '0')                  AS return_station_id,
    TRY_CAST(trim(`이용시간(분)`) AS INTEGER)             AS duration_min,
    TRY_CAST(trim(`이용거리(m)`) AS DOUBLE)               AS distance_m,
    trim(`이용자종류`)                                    AS user_type_raw,
    trim(`성별`)                                          AS gender_raw,
    TRY_CAST(trim(`생년`) AS INTEGER)                     AS birth_year,
    CAST(year(date_parse(trim(`대여일시`), '%Y-%m-%d %H:%i:%s')) AS INTEGER) AS rent_year
  FROM team5_db.l0_bike_rental_history_utf8_v2
  WHERE trim(`대여일시`) <> ''
    -- [확인됨: 발표자료 p.8] 이상치 필터: 이용시간 1분 미만 또는 180분 초과 제외, 이동거리 0 이하 제거
    AND TRY_CAST(trim(`이용시간(분)`) AS INTEGER) BETWEEN 1 AND 180
    AND TRY_CAST(trim(`이용거리(m)`) AS DOUBLE) > 0
)
SELECT
  date_format(rent_ts, '%Y-%m-%d')                       AS base_date,
  CAST(hour(rent_ts) AS VARCHAR)                         AS rental_hour,
  date_format(return_ts, '%Y-%m-%d')                     AS return_date,
  CAST(hour(return_ts) AS VARCHAR)                       AS return_hour,
  rent_station_id,
  return_station_id,
  CAST(duration_min AS VARCHAR)                          AS duration_min,
  CAST(distance_m AS VARCHAR)                            AS distance_m,
  -- [검증됨: 샘플] avg_speed_kmh = distance_m / (duration_min * 60) * 3.6 (샘플 1,000/1,000행 소수 1자리 일치)
  --   발표자료 p.8은 '이동거리(km) ÷ 이용시간(h), 소수 둘째 자리'로 기재. 소수 자릿수 차이는 README에 기록
  CAST(round(distance_m / (duration_min * 60.0) * 3.6, 1) AS VARCHAR) AS avg_speed_kmh,
  -- [확인됨: 발표자료 p.8] 이용시간 20분 이상 AND 이동거리 2,000m 이상 → LEISURE, 그 외 COMMUTE
  CASE WHEN duration_min >= 20 AND distance_m >= 2000 THEN 'LEISURE' ELSE 'COMMUTE' END AS riding_purpose,
  COALESCE(NULLIF(user_type_raw, ''), 'UNKNOWN')         AS user_type,
  -- [샘플 관측] 성별 결측은 UNKNOWN 치환 (샘플 L1 UNKNOWN 356행). 발표자료 규칙 없음
  COALESCE(NULLIF(gender_raw, ''), 'UNKNOWN')            AS gender,
  -- [확인됨: 발표자료 p.8] 연령대 = 대여 연도 - 출생연도 구간화 (10대~60대이상, 결측 UNKNOWN)
  CASE
    WHEN birth_year IS NULL THEN 'UNKNOWN'
    WHEN rent_year - birth_year < 20 THEN '10대'
    WHEN rent_year - birth_year < 30 THEN '20대'
    WHEN rent_year - birth_year < 40 THEN '30대'
    WHEN rent_year - birth_year < 50 THEN '40대'
    WHEN rent_year - birth_year < 60 THEN '50대'
    ELSE '60대이상'
  END                                                    AS age_group,
  CAST(year(rent_ts) AS VARCHAR)                         AS year,
  lpad(CAST(month(rent_ts) AS VARCHAR), 2, '0')          AS month
FROM base;

-- ---------------------------------------------------------------------
-- 2-2. 대여소 정제 : 대여소 번호 패딩, 이름 공백 제거, 권역 매핑
-- ---------------------------------------------------------------------
-- [자리표시자] station_zone 매핑 규칙 미확인. 권역 매핑 테이블(team5_db.station_zone_map)을
--              별도로 준비해야 함. 자치구만으로는 권역이 결정되지 않음(샘플에서 동일 자치구에 두 권역 공존).
CREATE TABLE team5_db.l1_bike_stations_rebuilt
WITH (format = 'PARQUET', external_location = 's3://<TEAM5_BUCKET>/l1_rebuilt/bike_stations/') AS
SELECT
  lpad(trim(s.`대여소 번호`), 5, '0')                    AS station_id,   -- [검증됨] 5자리 패딩
  trim(s.`대여소명`)                                     AS station_name, -- [검증됨] 앞뒤 공백 제거
  trim(s.`자치구`)                                       AS district,
  trim(s.`위도`)                                         AS latitude,
  trim(s.`경도`)                                         AS longitude,
  CAST(COALESCE(TRY_CAST(trim(s.`설치형태_lcd_거치대수`) AS INTEGER), 0)
     + COALESCE(TRY_CAST(trim(s.`설치형태_qr_거치대수`) AS INTEGER), 0) AS VARCHAR) AS total_racks,
  COALESCE(z.station_zone, 'UNMAPPED')                   AS station_zone  -- [자리표시자] 매핑 미확인
FROM team5_db.l0_bike_stations s
LEFT JOIN team5_db.station_zone_map z
  ON lpad(trim(s.`대여소 번호`), 5, '0') = z.station_id;

-- ---------------------------------------------------------------------
-- 2-3. 기상 정제 : is_rain, weather_grade
-- ---------------------------------------------------------------------
-- [검증됨] is_rain = (rainfall > 0)  (샘플 500/500행 일치)
-- [자리표시자] weather_grade 임계값 미확인. 아래 기준은 자리표시자이며 원본 확인 후 교체할 것.
--              현재 샘플 L1 weather에는 BAD(431행), NORMAL(69행)만 존재하고 OPTIMAL은 없음.
CREATE TABLE team5_db.l1_weather_rebuilt
WITH (format = 'PARQUET', external_location = 's3://<TEAM5_BUCKET>/l1_rebuilt/weather/') AS
WITH w AS (
  SELECT
    date_format(date_parse(trim(`일시`), '%Y-%m-%d %H:%i'), '%Y-%m-%d') AS base_date,
    CAST(hour(date_parse(trim(`일시`), '%Y-%m-%d %H:%i')) AS VARCHAR)  AS base_hour,
    TRY_CAST(trim(`기온(°c)`) AS DOUBLE)                              AS temp,
    COALESCE(TRY_CAST(trim(`강수량(mm)`) AS DOUBLE), 0.0)             AS rainfall, -- [추정] 결측은 0 치환
    TRY_CAST(trim(`풍속(m/s)`) AS DOUBLE)                             AS wind_speed,
    TRY_CAST(trim(`습도(%)`) AS DOUBLE)                               AS humidity
  FROM team5_db.l0_weather
)
SELECT
  base_date,
  base_hour,
  CAST(temp AS VARCHAR)       AS temp,
  CAST(rainfall AS VARCHAR)   AS rainfall,
  CAST(wind_speed AS VARCHAR) AS wind_speed,
  CAST(humidity AS VARCHAR)   AS humidity,
  CASE WHEN rainfall > 0 THEN '1' ELSE '0' END AS is_rain,           -- [검증됨]
  -- [자리표시자] 등급 기준. 자리표시자이며 원본 확인 후 교체
  CASE
    WHEN rainfall > 0 THEN 'BAD'
    WHEN temp BETWEEN 5 AND 28 AND wind_speed < 5 THEN 'OPTIMAL'  -- 임시 기준
    ELSE 'NORMAL'
  END                         AS weather_grade,
  substr(base_date, 1, 4)     AS year
FROM w;
