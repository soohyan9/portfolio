-- utf8 변환 전/후 테이블 행 수 비교
-- 변환 전
SELECT COUNT(*) AS row_count
FROM team5_db.l0_bike_rental_history
WHERE year = '2023'
-- 결과: 44,905,158

-- 변환 후
SELECT COUNT(*) AS row_count
FROM team5_db.l0_bike_rental_history_utf8
WHERE year = '2023'
-- 결과: 44,905,158