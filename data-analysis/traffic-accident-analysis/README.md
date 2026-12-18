# Traffic Accident Risk Analysis

## 1. Project Overview
한국도로교통공단 최근 5개년 교통사고 데이터를 활용해 시간대별 기상·노면 상태에 따른 사고 발생 패턴을 분석·시각화한 프로젝트입니다. 통행량이 집중되는 시간대(16~20시)의 단순 빈도 편향을 보정하기 위해 **교차 정규화(Cross-Normalization)** 기반의 **Risk Index**를 산출하고, 히트맵과 로그 스케일 꺾은선 그래프로 위험 집중 구간을 도출했습니다.

## 2. Key Analysis & Findings
- **교차 정규화 (Risk Index):** `관측 빈도 ÷ 기대 빈도`로 기준선(`RI = 1`) 대비 상대적 위험 배수 산정
- **기상 요인:** 안개 조건에서 새벽 **4시~6시 최대 7.92배**, **6시~8시 6.29배** 위험 집중
- **노면 요인:** 서리/결빙(블랙아이스) 조건에서 출근 시간대 **6시~8시 2.37배**, **8시~10시 1.98배** 위험 집중
- **시각화:** `TwoSlopeNorm` 기반 대칭 컬러맵 히트맵 및 극단치 스케일 보정을 위한 로그 스케일 꺾은선 그래프 적용

## 3. Tech Stack

| 기술                 | 주요 역할                                 |
| :----------------- | :------------------------------------ |
| **Python**         | 데이터 전처리, 통계 계산 및 시각화 자동화              |
| **pandas / numpy** | 엑셀 파싱, 필터링 및 기대빈도 벡터 연산               |
| **matplotlib**     | Risk Index 히트맵 및 꺾은선(일반/로그 스케일) 차트 생성 |
| **openpyxl**       | 집계 결과(사고건수·기대빈도·Risk Index) 엑셀 시트별 저장 |

## 4. How to Run

### 4-1. 패키지 설치
```bash
pip install pandas openpyxl matplotlib numpy
```


*(한글 폰트 깨짐 방지를 위해 `NanumGothic` 폰트 설치가 필요합니다. Linux/Colab 환경 기준:)*
```bash
sudo apt-get install -y fonts-nanum
sudo fc-cache -fv
rm -rf ~/.cache/matplotlib
```

### 4-2. 입력 데이터 준비
`cross_normalization.py`와 같은 경로에 아래 엑셀 파일을 배치합니다.
- `기상상태x시간대별_5년.xlsx`
- `노면상태x시간대별_5년.xlsx`

### 4-3. 실행
```bash
python src/cross_normalization.py
```
실행이 완료되면 `result/` 폴더가 자동 생성되며 아래 결과물이 저장됩니다.
- `기상_RiskIndex_히트맵.png` / `노면_RiskIndex_히트맵.png`
- `기상_RiskIndex_꺾은선.png` / `기상_RiskIndex_꺾은선_로그.png` / `노면_RiskIndex_꺾은선.png`
- `CrossNormalization_집계결과.xlsx`

## 5. Visualization Results
### 5-1. 기상 상태별 Risk Index
![기상 상태별 Risk Index 히트맵|595](./result/기상_RiskIndex_히트맵.png)

### 5-2. 노면 상태별 Risk Index
![노면 상태별 Risk Index 히트맵|595](./result/노면_RiskIndex_히트맵.png)

## 6. Repository Structure
```
traffic-accident-analysis/
├── README.md
├── data/
│   └── README.md
├── src/
│   └── cross_normalization.py
├── docs/
│   └── presentation.pdf
└── result/
    ├── 기상_RiskIndex_히트맵.png
    ├── 노면_RiskIndex_히트맵.png
    ├── 기상_RiskIndex_꺾은선.png
    ├── 기상_RiskIndex_꺾은선_로그.png
    └── 노면_RiskIndex_꺾은선.png
```