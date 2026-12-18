-- =====================================================================
-- 04_validation_and_export.sql
-- 실행 이력(SQL.csv)에서 team5 쿼리 중 성공한 검증·내보내기 쿼리만 채택.
-- 채택 기준: 실행 상태 SUCCEEDED, team5 테이블 대상, 데이터 검증 또는 샘플 내보내기 목적.
-- 제외: 실패 쿼리 4건(테이블명 오타·컬럼 표기 오류 디버깅), 다른 팀(team1·team2) 쿼리, 연결 테스트(SELECT 1).
-- 주의: 실행 이력에는 쿼리 텍스트와 상태·시간만 있고 결과값은 없습니다.
-- =====================================================================

-- ---------------------------------------------------------------------
-- A. 카탈로그 검증  (SUCCEEDED, 2026-12-14 19:57:33)
-- ---------------------------------------------------------------------
SHOW TABLES IN team5_db;

-- ---------------------------------------------------------------------
-- B. DDL 확인  (SUCCEEDED, 2026-12-14 21:11:49)
--    L2 재배치 계획 테이블의 실제 정의를 조회해 01_ddl_tables.sql과 대조하는 용도
-- ---------------------------------------------------------------------
SHOW CREATE TABLE team5_db.l2_station_rebalance_plan;

-- ---------------------------------------------------------------------
-- C. 건수 검증  (SUCCEEDED, 2026-12-14 09:35:29)
--    2023년 1월 대여 건수 확인. 같은 조건의 실패 쿼리 3건(컬럼명 표기 오류)은 제외함.
-- ---------------------------------------------------------------------
SELECT COUNT(*) AS row_count
FROM team5_db.l0_bike_rental_history
WHERE year = '2023'
  AND SUBSTR('대여일시', 6, 2) = '01';

-- ---------------------------------------------------------------------
-- D. 샘플 내보내기 (GitHub data/sample 생성용)
--    아래 행 수는 data/sample 파일의 실제 행 수와 일치함 (헤더 제외)
-- ---------------------------------------------------------------------
-- D-1. L0 대여 이력 → data/sample/l0/l0_bike_rental_history_sample.csv (1,000행)
SELECT * FROM l0_bike_rental_history_utf8_v2 LIMIT 1000;
-- D-2. L0 대여소 → data/sample/l0/l0_bike_stations_sample.csv (500행)
SELECT * FROM l0_bike_stations LIMIT 500;
-- D-3. L0 기상 → data/sample/l0/l0_weather_sample.csv (500행)
SELECT * FROM l0_weather LIMIT 500;
-- D-4. L1 대여 이력 → data/sample/l1/l1_bike_rental_history_sample.csv (1,000행)
SELECT * FROM l1_bike_rental_history LIMIT 1000;
-- D-5. L1 대여소 → data/sample/l1/l1_bike_stations_sample.csv (500행, 마지막 실행본 기준)
SELECT * FROM l1_bike_stations LIMIT 500;
-- D-6. L1 기상 → data/sample/l1/l1_weather_sample.csv (500행)
SELECT * FROM l1_weather LIMIT 500;
-- D-7. L2 예측 → data/sample/l2/l2_ml_demand_forecast_sample.csv (5,000행)
SELECT * FROM l2_ml_demand_forecast LIMIT 5000;
-- D-8. L2 재배치 계획 → data/sample/l2/l2_station_rebalance_plan_sample.csv (5,000행)
SELECT * FROM l2_station_rebalance_plan LIMIT 5000;
-- D-9. L2 지표 → data/sample/l2/l2_ml_metrics.csv (2행, 전체 조회)
SELECT * FROM l2_ml_metrics;
-- D-10. L2 피처 중요도 → data/sample/l2/l2_ml_feature_importance.csv (17행, 전체 조회)
SELECT * FROM l2_ml_feature_importance;

-- =====================================================================
-- E. 실측 검증 쿼리 (재현용)
--    아래 쿼리는 2.4절·부록의 수치를 다시 얻기 위한 작성본입니다.
--    컬럼명은 02_l1_etl_transform.sql의 CTAS 정의를 따릅니다.
--    이 파일 작성 시 쿼리를 다시 실행하지는 않았습니다. 실행 결과는 2.4절의 실측값과 대조해야 합니다.
-- =====================================================================

-- ---------------------------------------------------------------------
-- E-1. L0 → L1 조건별 제외 건수 (COUNT_IF)
--      2.4절 퍼널과 '조건별 제외 건수' 표의 근거
--      기대값(실측): 전체 258,669,557 / 거리 ≤ 0 또는 결측 24,862,213
--                   시간 이상치 654,514 / 대여 ID 결측 2 / 반납 ID 결측 1,180,592
--      주의: 두 조건은 중복되므로 두 건수의 합은 감소분(24,940,371)보다 큽니다.
-- ---------------------------------------------------------------------
SELECT
  COUNT(*)                                                                             AS l0_total,
  COUNT_IF(TRY_CAST(trim(`이용거리(m)`) AS DOUBLE) IS NULL
        OR TRY_CAST(trim(`이용거리(m)`) AS DOUBLE) <= 0)                               AS dist_le0_or_null,
  COUNT_IF(TRY_CAST(trim(`이용시간(분)`) AS INTEGER) < 1
        OR TRY_CAST(trim(`이용시간(분)`) AS INTEGER) > 180)                            AS time_outlier,
  COUNT_IF(`대여 대여소번호` IS NULL OR trim(`대여 대여소번호`) = '')                      AS rent_id_null,
  COUNT_IF(`반납대여소번호` IS NULL OR trim(`반납대여소번호`) = '')                        AS return_id_null
FROM team5_db.l0_bike_rental_history_parquet;

-- ---------------------------------------------------------------------
-- E-2. L1 정합성 검증 (최종 적재 건수와 ID 매핑률)
--      2.4절 '정합성 검증 결과' 표의 근거 (캡처 Query 15와 같은 항목)
--      기대값(실측): 2016~2025 / 233,729,186 / 대여 ID 233,729,156 / 반납 ID 233,285,779 (99.81%)
--      반납 미매핑 = total − has_return_id = 443,407 (0.19%)
-- ---------------------------------------------------------------------
SELECT
  MIN(year)                                                                AS min_year,
  MAX(year)                                                                AS max_year,
  COUNT(*)                                                                 AS total_valid_cnt,
  COUNT_IF(rent_station_id IS NOT NULL)                                    AS has_rent_id,
  ROUND(100.0 * COUNT_IF(rent_station_id IS NOT NULL) / COUNT(*), 2)       AS rent_map_pct,
  COUNT_IF(return_station_id IS NOT NULL)                                  AS has_return_id,
  ROUND(100.0 * COUNT_IF(return_station_id IS NOT NULL) / COUNT(*), 2)     AS return_map_pct,
  COUNT(*) - COUNT_IF(return_station_id IS NOT NULL)                       AS return_unmapped
FROM team5_db.l1_bike_rental_history;

-- ---------------------------------------------------------------------
-- E-3. L2 재배치 권고 전체 집계 (ADD / REMOVE / KEEP)
--      4.3절 '전체 집계' 표의 근거
--      기대값(실측): KEEP 199,030건 (0대) / ADD 3,350건 (10,218대) / REMOVE 1,491건 (5,467대) / 합계 203,871건
--      adjust_count는 ADD에서 양수, REMOVE에서 음수이므로 ABS로 대수를 합산합니다.
-- ---------------------------------------------------------------------
SELECT
  adjust_action,
  COUNT(*)                        AS row_cnt,
  SUM(ABS(adjust_count))          AS total_bikes
FROM team5_db.l2_station_rebalance_plan
GROUP BY adjust_action
ORDER BY adjust_action;

SELECT COUNT(*) AS total_rows FROM team5_db.l2_station_rebalance_plan;   -- 기대값 203,871

-- ---------------------------------------------------------------------
-- E-4. 대여 대여소 ID 미매핑 원인 분해 (2.4절 '대여 ID 미매핑 실측 분해' 표의 근거)
--      기대값(실측): raw_null_cnt = 2 / ST- 단독 레코드 = 50 / L1 rent_station_id IS NULL = 30
--                    L1 NULL 연도 분포: 2016년 3건, 2017년 25건, 2021년 2건
--      구형·폐쇄 대여소 ID(ST-)가 l1_station_id_map에 없어 LEFT JOIN 결과가 NULL로 보존된 것으로 설명됩니다.
--      작성본: 이 쿼리는 실행하지 않았습니다. 사용자가 실행한 쿼리 텍스트가 없어 같은 조건으로 재작성했습니다.
-- ---------------------------------------------------------------------
-- (1) L0 원본 대여 대여소번호 결측과 ST- 접두 ID
SELECT
  COUNT_IF(`대여 대여소번호` IS NULL OR trim(`대여 대여소번호`) = '')   AS raw_null_cnt,
  COUNT_IF(trim(`대여 대여소번호`) LIKE 'ST-%')                          AS st_prefix_cnt
FROM team5_db.l0_bike_rental_history_parquet;

-- (2) L1 최종 대여 대여소 ID 결측의 연도별 분포
SELECT year, COUNT(*) AS null_rent_id_cnt
FROM team5_db.l1_bike_rental_history
WHERE rent_station_id IS NULL
GROUP BY year
ORDER BY year;
