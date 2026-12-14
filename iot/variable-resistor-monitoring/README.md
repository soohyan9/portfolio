# IoT Variable Resistor Data Monitoring System

## 1. Project Overview
아두이노와 가변저항을 활용하여 센서 데이터를 수집하고, Python 프로그램을 통해 데이터를 처리한 후 데이터베이스에 저장하는 IoT 데이터 모니터링 시스템입니다.
가변저항의 값 변화를 감지하고, 일정 시간 동안 추가적인 변화가 없을 때 데이터를 전송하도록 구현했습니다.
Python에서는 멀티스레드와 Queue를 활용하여 데이터 수신과 데이터베이스 저장 작업을 분리하고, 수집된 데이터를 시간 정보와 함께 저장합니다.

## 2. System Architecture
### Data Processing Flow
Arduino → Serial Communication → Python → Queue → MySQL

1. **Arduino**: 가변저항 값 측정 및 변화 감지
2. **Serial Communication**: 측정값과 상태 정보 전송
3. **Python Thread 1**: 시리얼 데이터 수신 및 Queue 적재
4. **Queue**: 스레드 간 데이터 전달
5. **Python Thread 2**: Queue에서 데이터 추출 및 DB 저장
6. **MySQL**: 측정값과 로그 시간 저장

## 3. Main Features
### 3-1. Arduino - Sensor Data Collection
- A0 핀을 통해 가변저항 값 지속적으로 측정
- 이전 측정값과 현재 측정값의 차이가 5 이상일 때 값 변경 감지
- 값 변경 후 0.3초 동안 추가적인 변화가 없으면 데이터 전송
- 가변저항 값을 기준으로 상태 정보 구분
    - 500 이상: ON
    - 500 미만: OFF
- 측정값과 상태 정보를 시리얼 통신으로 전송
    
### 3-2. Python - Data Processing
- 시리얼 통신을 통한 Arduino 데이터 수신
- 멀티스레드를 활용하여 데이터 수신과 DB 저장 작업 분리
- 수신 데이터를 value와 status로 분리
- Queue를 이용한 스레드 간 데이터 전달
- 데이터 수신 시점의 현재 시간 정보를 함께 기록
- Ctrl + C 입력 시 프로그램 안전 종료
    
### 3-3. Database - Data Storage

| 컬럼명      | 설명             |
| -------- | -------------- |
| id       | 데이터 고유 식별자     |
| log_time | 데이터 저장 시간      |
| value    | 가변저항 측정값       |
| status   | ON / OFF 상태 정보 |

## 4. Tech Stack
- **Programming Language**: C/C++, Python
- **Hardware**: Arduino
- **Database**: MySQL
- **Communication**: Serial Communication
- **Concurrency**: Multi-threading, Queue
    
## 5. Repository Structure
```
iot-variable-resistor-monitoring/
│
├── README.md
│
├── arduino/
│   └── variable-resistor.ino
│
├── python/
│   └── main.py
│
├── sql/
│   └── create-table.sql
│
└── docs/
    ├── python-execution.png
    └── database-result.png
```