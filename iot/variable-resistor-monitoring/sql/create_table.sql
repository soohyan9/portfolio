USE bigdatadb;

CREATE TABLE potentiometer_log (
    id INT AUTO_INCREMENT PRIMARY KEY,
    log_time DATETIME,
    value INT,
    status VARCHAR(10)
);

select * from potentiometer_log;