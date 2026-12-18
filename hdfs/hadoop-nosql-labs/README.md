# Hadoop & NoSQL Labs
## Overview
데이터 플랫폼의 주요 처리 흐름을 이해하고, 이를 온프레미스 Hadoop 생태계에서 직접 구성·실습한 기록입니다. Sqoop·Flume을 활용한 데이터 수집부터 HDFS 저장, Hive 배치 분석 및 파티셔닝, HBase 분산 NoSQL 스키마 설계까지 데이터 플랫폼의 핵심 처리 과정을 구축·검증하고 트러블슈팅했습니다.

## Big Data Platform Architecture
`✅`는 본 저장소에서 직접 실습하고 검증한 기술을 나타냅니다.

```
[1. 수집 (Ingestion)]
  ├── 정형 RDB (MariaDB/MySQL) ── Sqoop ✅
  └── 비정형/로그/파일 ────────── Flume ✅, NiFi(GUI)
                                      │
                                      ▼
[2. 저장 (Storage)]            HDFS (분산 파일 시스템) ✅
                                 │              │
                  ┌──────────────┘              └──────────────┐
                  ▼                                            ▼
[3. 처리·분석] 배치 전처리/DW (OLAP)              실시간 조회/NoSQL (OLTP)
               • Pig (전처리)                     • HBase (HDFS 위 NoSQL) ✅
               • Hive (SQL/파티셔닝) ✅           • Cassandra / MongoDB
               • Spark (대용량 처리)                (별도 분산 NoSQL)
                  │
                  ▼
[4. 클라우드 확장 (AWS)]
  S3 (HDFS 대응) → Glue (ETL/데이터 카탈로그) → Athena / Redshift (Hive 대응, 분석 계층) → QuickSight (시각화)
```
## Hands-on Labs
### 01. Ingestion
- Sqoop을 활용한 RDB 데이터 수집 및 HDFS 적재
- Flume을 활용한 로그 데이터 수집 및 HDFS Parquet 적재
- YARN 작업 실행 관련 오류 분석 및 트러블슈팅

### 02. Processing
- Hive 정적 파티셔닝을 통한 배치 데이터 관리 및 조회 최적화
- HBase 스키마 설계, Region Pre-splitting 및 TTL 설정을 통한 데이터 관리

### Technology Overview

| 기술        | 주요 역할                                   |
| :-------- | :-------------------------------------- |
| **Sqoop** | RDB(MySQL/MariaDB)와 HDFS 간 정형 데이터 수집·적재 |
| **Flume** | 로그·비정형 데이터의 실시간 수집 및 HDFS 적재            |
| **HDFS**  | 대용량 데이터를 분산 저장하는 파일 시스템                 |
| **Hive**  | SQL 기반 데이터 조회 및 배치 분석을 지원하는 데이터 웨어하우스   |
| **HBase** | HDFS 기반의 분산 NoSQL 데이터 저장 및 조회 시스템       |

## Repository Structure
```text
hadoop-nosql-labs/
├── README.md
├── 01_ingestion/
│   ├── sqoop-rdb-to-hdfs.pdf
│   └── flume-log-spooling.pdf
└── 02_processing/
    ├── hive-partitioning.pdf
    └── hbase-schema-design.pdf
```