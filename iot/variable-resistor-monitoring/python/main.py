import serial
import threading
from queue import Queue
from datetime import datetime
import pymysql
import time

ser = serial.Serial('COM10', 9600)

q = Queue()

# Thread 1 :시리얼 수신
def serial_thread():
    while True:
        try:
            data = ser.readline().decode().strip()
            if data == "":
                continue
            print("수신:", data)
            value, status = data.split(',')
            q.put((value, status))
        except Exception as e:
            print("시리얼 오류:", e)

# Thread 2 :DB 저장
def db_thread():
    conn = pymysql.connect(
        host='127.0.0.1',
        user='root',
        password='root',
        database='bigdatadb',
        charset='utf8'
    )
    curr = conn.cursor()
    while True:
        value, status = q.get()
        now = datetime.now()
        sql = """
        INSERT INTO potentiometer_log
        (log_time, value, status)
        VALUES (%s, %s, %s)
        """
        curr.execute(
            sql,
            (now, value, status)
        )
        conn.commit()
        print("DB 저장 완료")

# 쓰레드 생성
t1 = threading.Thread(target=serial_thread, daemon=True)
t2 = threading.Thread(target=db_thread, daemon=True)

t1.start()
t2.start()

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("프로그램 종료")
    ser.close()