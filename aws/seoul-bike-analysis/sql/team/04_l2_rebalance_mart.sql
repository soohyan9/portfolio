-- =====================================================================
-- 03_l2_rebalance_mart.sql
-- 수요 예측 기반 순유입 · 권장 대수 · 증감 대수 산출 및 ADD / REMOVE / KEEP 판정 (L2 BI 마트)
-- 실행 순서: 01 이후 (02와 독립)
-- 입력 : team5_db.l2_station_rebalance_plan (pred_rental_count, pred_return_count, total_racks 포함)
-- 출력 : team5_db.mart_station_rebalance
--
-- [상태 고지] 이 파일은 실행 이력(SQL.csv)에 없는 작성본입니다. 아래 식은 샘플 CSV 5,000행에 대한
--            Python 재계산으로 전수 일치를 확인했습니다 (SQL로는 실행하지 않음).
--
-- 산출식
--   1) pred_net_flow      = pred_return_count − pred_rental_count              [샘플 5,000/5,000 일치]
--   2) recommended_bikes  = CEIL(total_racks × 0.5)  (거치대 총량의 50%를 목표 재고로 둠, 발표자료 p.9)
--                                                                              [샘플 5,000/5,000 일치]
--   3) 판정 (샘플 경계) : ADD ≤ −2.0, REMOVE ≥ +2.0, 그 외 KEEP               [샘플 전수 확인]
--      ※ 발표자료 p.9·p.16은 '±3대 기준'으로 기재. 샘플에서는 ±3대로 분류되지 않음
--        (ADD의 최소 증감 2대 6행, REMOVE 최대 절댓값 2대 1행 존재). 차이는 보고서 4.4절 참조.
--   4) adjust_count (증감 대수)
--        ADD    = +LEAST(CEIL(−pred_net_flow), total_racks)
--        REMOVE = −LEAST(CEIL(+pred_net_flow), total_racks)
--        KEEP   = 0                                                           [샘플 5,000/5,000 일치]
--      거치대 수 상한(total_racks)에서 잘리는 경우가 있음 (샘플: 순유입 27.58, 거치대 10 → 증감 −10).
-- =====================================================================

CREATE TABLE team5_db.mart_station_rebalance
WITH (format = 'PARQUET', external_location = 's3://<TEAM5_BUCKET>/l2_mart/station_rebalance/') AS
WITH src AS (
  SELECT
    station_id,
    station_name,
    district,
    station_zone,
    day_type,
    TRY_CAST(target_hour AS INTEGER)        AS target_hour,
    weather_grade,
    TRY_CAST(total_racks AS INTEGER)        AS total_racks,
    TRY_CAST(pred_rental_count AS DOUBLE)   AS pred_rental_count,
    TRY_CAST(pred_return_count AS DOUBLE)   AS pred_return_count
  FROM team5_db.l2_station_rebalance_plan
),
calc AS (
  SELECT
    *,
    pred_return_count - pred_rental_count AS pred_net_flow                -- 1)
  FROM src
)
SELECT
  station_id,
  station_name,
  district,
  station_zone,
  day_type,
  target_hour,
  weather_grade,
  total_racks,
  pred_rental_count,
  pred_return_count,
  pred_net_flow,
  CAST(CEIL(total_racks * 0.5) AS INTEGER) AS recommended_bikes,           -- 2)
  CASE                                                                      -- 3)
    WHEN pred_net_flow <= -2.0 THEN 'ADD'
    WHEN pred_net_flow >=  2.0 THEN 'REMOVE'
    ELSE 'KEEP'
  END AS adjust_action,
  CAST(                                                                     -- 4)
    CASE
      WHEN pred_net_flow <= -2.0 THEN  LEAST(CEIL(-pred_net_flow), total_racks)
      WHEN pred_net_flow >=  2.0 THEN -LEAST(CEIL( pred_net_flow), total_racks)
      ELSE 0
    END
  AS INTEGER) AS adjust_count
FROM calc;
