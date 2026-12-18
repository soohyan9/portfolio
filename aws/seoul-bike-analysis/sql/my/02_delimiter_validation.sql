-- 1) station 구분자 처리 전/후 테이블 비교
-- 구분자 처리 후
SELECT * 
FROM team5_db.l0_bike_stations_parquet 
WHERE "상세주소" LIKE '%,%'; 
--결과에 해당하는 대여소번호: '542', '1177', '1501', '1533', '1735', '1869', '2706', '3917', '3971'

-- 구분자 처리 전
SELECT *
FROM team5_db.l0_bike_stations
WHERE "대여소 번호" IN ('542', '1177', '1501');


-- 2) rental history 구분자 처리 전/후 테이블 비교
SELECT * 
FROM team5_db.l0_bike_rental_history_parquet 
WHERE year = '2025' AND "대여 대여소명" LIKE '%마곡엠밸리14단지 버스정류장%'