# Fine-tuning Project

## 1. Project Overview
Smilegate AI의 UnSmile 데이터셋을 활용하여 한국어 댓글의 악성 표현 및 혐오 유형을 탐지하는 다중 레이블 텍스트 분류 팀 프로젝트입니다.  
하나의 댓글에 여러 혐오 유형이 동시에 포함될 수 있다는 점을 고려하여 다중 레이블 분류 모델을 구축하고, 모델별 성능을 비교했습니다.

### Project Workflow
1. Data Preprocessing
2. Model Fine-tuning
3. Performance Evaluation
4. Error Analysis

### Models
- Baseline: TF-IDF + Logistic Regression
- Full Fine-tuning: KcBERT
- LoRA Fine-tuning: KcBERT + LoRA (v1, v2)

## 2. My Contribution
**Performance Evaluation**
모델별 예측 결과를 바탕으로 한 성능 지표 산출 및 비교·분석
- Baseline, KcBERT Full Fine-tuning, LoRA v1/v2 성능 비교
- Micro F1 및 Macro F1 평가
- Precision, Recall 및 클래스별 F1-score 분석
- KcBERT의 Epoch별 성능 변화 분석
- 평가 결과 정리 및 보고서 작성

## 3. Performance Evaluation
### Evaluation Results
모델별 성능을 비교한 결과, KcBERT 전체 파인튜닝 모델이 가장 높은 성능을 보였습니다. LoRA v2는 전체 파라미터 중 일부만 학습하면서도 Baseline과 LoRA v1보다 향상된 성능을 보였습니다.

### Evaluation Metrics
- Micro F1-score
- Macro F1-score
- Precision
- Recall
- Class-wise F1-score

## 4. Dataset
- **Dataset:** Smilegate AI Korean UnSmile Dataset
- **Source:** [UnSmile Dataset](https://github.com/smilegate-ai/korean_unsmile_dataset)
- **License:** [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/)
※ 원본 데이터에 `labels` 열을 추가하여 평가에 활용했으며, 데이터 파일은 라이선스 조건을 고려하여 저장소에 포함하지 않았습니다.

## 5. Repository Structure
```
fine-tuning/
├── README.md
├── src/
│   └── model_evaluation.ipynb
└── results/
    ├── performance_evaluation_report.pdf
	├── performance_evaluation_screenshots.pdf
    └── performance_evaluation_slides.pdf
```