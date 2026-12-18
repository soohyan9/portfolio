# Smart Farm Tomato Growth Prediction
## 1. Project Overview
스마트팜의 환경 데이터와 조사 주차를 활용하여 토마토의 생육 지표를 예측하는 프로젝트입니다.
환경 요인과 토마토 생육 지표 간의 관계를 분석하고, 머신러닝 모델을 적용하여 생육 지표별 예측 성능을 비교했습니다.

## 2. Dataset
- **Data Source:** [스마트팜코리아 데이터마트](https://www.smartfarmkorea.net/datamart/fclty/list.do)
- **Dataset:** 시설원예 데이터셋
- **Crop:** 토마토
- **Data Period:** 7주차~38주차
- **Data Size:** 31개

### Input Features
- 조사 주차
- 내부 CO₂
- 내부 이슬점온도
- 내부 습도
- 내부 온도
- 외부 일사량
- 외부 온도

### Target Variables
- 초장
- 엽수
- 엽장
- 엽폭
- 줄기직경

## 3. Data Processing & Modeling
- 모델 학습에 사용할 변수 선정 및 불필요 컬럼 제거
- 학습 데이터와 테스트 데이터 8:2 분리
- KNN 모델 입력 변수에 StandardScaler 적용
- RandomForest 및 KNN 모델 학습

### Model Parameters

|Model|Parameters|
|---|---|
|RandomForest|n_estimators=500, max_depth=5|
|KNN|n_neighbors=3|

## 4. Model Evaluation
- RMSE: 평균제곱근오차
- R²: 결정계수
- Relative Error: 상대오차

## 5. Correlation Analysis
피어슨 상관계수를 활용하여 입력변수와 타깃 변수 간의 선형적 상관관계를 분석했습니다.

| Target Variable | Input Feature | Correlation |
| --------------- | ------------- | ----------- |
| 초장(mm)          | 조사 주차         | 0.994       |
| 엽수(개)           | 조사 주차         | 0.748       |
| 엽장(mm)          | 외부 일사량        | -0.634      |
| 엽폭(mm)          | 외부 일사량        | -0.734      |
| 줄기직경(mm)        | 내부 온도         | 0.389       |

초장과 엽수는 조사 주차와 높은 양의 상관관계를 보였으며, 엽장과 엽폭은 외부 일사량과 음의 상관관계를 보였습니다. 줄기직경은 내부 온도와 상대적으로 높은 양의 상관관계를 보였습니다.

※ 상관계수는 변수 간 선형적 연관성을 나타내며, 인과관계를 의미하지 않습니다.

## 6. Limitations
- 데이터 수가 31개로 제한적이어서 모델의 일반화 성능을 판단하는 데 한계가 있습니다.
- 향후 오픈 API를 활용하고, 농장별 식별자(`farm_id`)와 작물별 식별자(`crop_id`)를 도입하여 다양한 농장과 작물의 생육 데이터를 구분·통합함으로써 데이터 규모를 확장할 수 있습니다.

## 7. Repository Structure
```
smart-farm-prediction/
├── README.md
├── data/
│   └── tomato_growth.csv
├── notebooks/
│	└── tomato_growth_prediction.ipynb
└── docs/
	└── tomato_growth_prediction_report.pdf
```