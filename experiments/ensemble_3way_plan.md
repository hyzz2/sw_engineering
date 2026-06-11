# 앙상블 3종 기법 학습 계획 (RQ1 기반)

> **작성자**: B_ml-kg-support-agent  
> **작성일**: 2026-05-08  
> **참조**: `/home/hj/research/paper/RQ1/AGENTS.md`, `/home/hj/research/paper/RQ1/skill.md`  
> **목표**: paper/RQ1의 앙상블 가중치 3종 기법을 Moodia KG 자동 태깅 모델에 적용하여 성능 향상

---

## 1. paper/RQ1에서 식별한 앙상블 기법 3종

RQ1 AGENTS.md 및 skill.md를 읽어 다음 3종을 확정한다.  
(RQ1은 원래 4가지 기법을 비교하나, **가중치 구성**의 관점에서 3종으로 분류함)

### 기법 A — Uniform Soft Voting (균등 가중 소프트 보팅)

**정의**: 모든 모델의 예측 확률을 동일 가중치로 평균.

```
P_ensemble(c) = (1/M) × Σ_m P_m(c)
```

- M: 모델 수 (5)
- P_m(c): 모델 m의 클래스 c에 대한 소프트맥스 확률
- 가중치: w_m = 1/M = 0.2 (모든 모델 동일)

**특징**: 구현 최단, 해석 용이. 모델 간 성능 차이 무시.  
**Moodia 적용**: 기준 baseline 앙상블로 사용.

---

### 기법 B — Model-level Weighted Voting (모델별 단일 가중 보팅)

**정의**: 각 모델의 전체 검증세트 F1 Macro를 가중치로 사용. 모델 단위 가중.

```
w_m = softmax(F1_m / τ)
P_ensemble(c) = Σ_m w_m × P_m(c)
```

- F1_m: 모델 m의 검증세트 macro-F1
- τ: 소프트맥스 온도 (τ ∈ {0.1, 0.3, 0.5, 1.0} ablation)
- τ → 0: 최고 성능 모델 독점 / τ → ∞: 균등 가중으로 수렴

**특징**: 단순 성능 반영, 모델 간 상대적 우열 반영.  
**구현 위치 참조**: `/home/hj/research/emotion-v1/src/ensemble.py` (Weighted Voting 로직)

```python
import numpy as np

def model_weighted_voting(probas_list, val_f1_scores, tau=0.3):
    """
    probas_list: list of np.ndarray shape (N, 6), 각 모델의 예측 확률
    val_f1_scores: list of float, 검증세트 macro-F1 (모델별)
    tau: softmax 온도
    """
    f1 = np.array(val_f1_scores)
    weights = np.exp(f1 / tau)
    weights = weights / weights.sum()                    # shape: (M,)
    stacked = np.stack(probas_list, axis=0)              # (M, N, 6)
    weighted = (stacked * weights[:, None, None]).sum(0) # (N, 6)
    return weighted.argmax(axis=1)
```

---

### 기법 C — Per-emotion Weighted Voting (감정별 차등 가중 보팅)

**정의**: 각 감정 클래스별로 해당 감정에서 가장 우수한 모델에 더 높은 가중치 부여.

```
w_{m,e} = softmax(F1_{m,e} / τ)
P_ensemble(c) = Σ_m w_{m,c} × P_m(c)
```

- F1_{m,e}: 모델 m의 감정 e에 대한 per-class F1
- w_{m,e}: 감정별 가중치 행렬, shape (M, E), 각 감정 e에 대해 sum=1
- **핵심 아이디어**: 기쁨은 KLUE-RoBERTa 우세, 분노는 KoELECTRA 우세 등 감정별 전문 모델 활용

**근거**: per_emotion_stats.csv (단일 시드)에서 감정별 최우수 모델이 다름을 확인:

| 감정 | 최우수 모델 | F1 |
|---|---|---|
| 기쁨 | KLUE-RoBERTa | 0.883 |
| 당황 | KLUE-RoBERTa | 0.655 |
| 분노 | KoELECTRA | 0.767 |
| 불안 | KLUE-BERT | 0.664 |
| 상처 | KLUE-BERT | 0.632 |
| 슬픔 | KLUE-BERT | 0.716 |

**구현** (RQ1/skill.md 코드 인용):

```python
import numpy as np

def per_emotion_weights(F1_matrix, tau=0.3):
    """
    F1_matrix: np.ndarray shape (M, E) — 모델 × 감정 F1
    returns: weights shape (M, E), 각 감정 e에 대해 sum-to-1
    """
    e = np.exp(F1_matrix / tau)
    return e / e.sum(axis=0, keepdims=True)

def predict_per_emotion(probas_list, weights):
    """
    probas_list: list of np.ndarray (N, E) — 각 모델의 예측 확률
    weights: np.ndarray (M, E)
    returns: np.ndarray (N,) 예측 클래스
    """
    stacked = np.stack(probas_list, axis=0)              # (M, N, E)
    weighted = (stacked * weights[:, None, :]).sum(0)    # (N, E)
    return weighted.argmax(axis=1)
```

**τ ablation**: {0.1, 0.3, 0.5, 1.0} — τ=0.3이 RQ1 기본값.

---

## 2. 4번째 기법 — Hard Voting (참고용 baseline)

RQ1에서는 Hard/Soft/Weighted/Per-emotion-Weighted 4종을 비교한다.  
Hard Voting은 가중치 없는 다수결이므로 "가중치 구성" 관점의 3종 분류에서는 참고 기준선으로만 포함.

```python
from scipy.stats import mode
import numpy as np

def hard_voting(preds_list):
    """preds_list: list of np.ndarray (N,) — 각 모델의 클래스 예측"""
    stacked = np.stack(preds_list, axis=1)  # (N, M)
    result, _ = mode(stacked, axis=1)
    return result.flatten()
```

---

## 3. Two-Stage Training 파이프라인 재사용 방법

### 참조 위치 (read-only — 코드 복사 금지)

| 파일 | 경로 | 역할 |
|---|---|---|
| 학습 파이프라인 | `/home/hj/research/emotion-v1/src/train_models_twostage.py` | Stage 1 + Stage 2 전체 |
| 평가 스크립트 | `/home/hj/research/emotion-v1/src/evaluate_all_models.py` | 개별 모델 평가 |
| 앙상블 스크립트 | `/home/hj/research/emotion-v1/src/ensemble.py` | Hard/Soft/Weighted |
| 다중 시드 평가 | `/home/hj/research/paper/RQ1/scripts/run_multi_seed_eval.py` | 3-seed 재평가 |
| 감정별 앙상블 | `/home/hj/research/paper/RQ1/scripts/run_weighted_ensemble.py` | 4종 비교 |

### B에서의 호출 방식

B는 직접 학습하지 않고 emotion-v1의 **기존 체크포인트를 로드**하여 평가만 수행.  
새 데이터(v2 확장 후)로 학습이 필요한 경우에만 train_models_twostage.py 패턴을 참조해  
`experiments/scripts/train_b_models.py`(별도 파일)로 작성.

```python
# 체크포인트 로드 패턴 (참조용)
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch

MODEL_BASE_DIR = "/home/hj/research/emotion-v1/models"

def load_checkpoint(model_name: str, device: str = "cuda"):
    path = f"{MODEL_BASE_DIR}/{model_name}"
    tokenizer = AutoTokenizer.from_pretrained(path)
    model = AutoModelForSequenceClassification.from_pretrained(path).to(device)
    model.eval()
    return tokenizer, model
```

---

## 4. Moodia KG 자동 태깅 적용 시 수정점

### 4.1 라벨 체계
- emotion-v1: 6감정 (중립 제거)
- Moodia KG(A의 온톨로지): `ms:hasMood` — 동일 6감정 + 필요 시 중립 별도 처리
- **수정 불필요**: 라벨 매핑이 동일하므로 그대로 적용 가능

### 4.2 신뢰도 임계값 (KG 태깅용)
- 앙상블 최대 확률 ≥ 0.70: 자동 태깅 채택
- 0.50 ≤ 확률 < 0.70: 큐레이션 큐로 분리 (사람 검수)
- 확률 < 0.50: 태깅 보류

```python
CONFIDENCE_THRESHOLD = 0.70
CURATION_THRESHOLD   = 0.50

def tag_for_kg(probas, song_uri, emotion_names):
    """앙상블 확률 → KG 트리플 출력"""
    max_prob = probas.max()
    pred_emotion = emotion_names[probas.argmax()]

    if max_prob >= CONFIDENCE_THRESHOLD:
        status = "auto"
    elif max_prob >= CURATION_THRESHOLD:
        status = "curation"
    else:
        status = "skip"

    return {
        "uri": song_uri,
        "emotion": pred_emotion,
        "confidence": float(max_prob),
        "status": status,
    }
```

### 4.3 출력 트리플 형식 (A의 온톨로지 준수)

```turtle
# A의 스키마 prefix 사용 (A_kg-agent/ontology/ 기준)
@prefix ms: <http://moodia.kr/schema#> .

ms:song_12345 ms:hasMood ms:mood_슬픔 ;
              ms:moodConfidence "0.872"^^xsd:float ;
              ms:moodMethod "per_emotion_weighted_ensemble" .
```

---

## 5. 실험 매트릭스

| 실험 | 시드 × 모델 | 총 학습 횟수 | 비고 |
|---|---|---|---|
| baseline 재현 평가 | 3 seed × 5 PLM | 0회 (forward-pass만) | emotion-v1 체크포인트 재사용 |
| 앙상블 3종 비교 | 3 seed × 3 기법 | 0회 (집계만) | 위 체크포인트 기반 |
| 확장 데이터 재학습 (Phase 2) | 3 seed × 5 PLM | **15회** | 사용자 OK 후 |

---

## 6. τ ablation 계획

| τ 값 | 특성 | 비고 |
|---|---|---|
| 0.1 | 최고 성능 모델 독점 (winner-takes-all) | |
| 0.3 | **기본 권장** (RQ1 기본값) | 실험 기준 |
| 0.5 | 중간 균형 | |
| 1.0 | 균등 가중과 유사 | |

---

## 7. 예상 학습 시간 및 GPU 자원

> 베이스라인 평가(forward-pass)는 학습 없음.  
> 확장 데이터 재학습이 필요한 경우 아래 추정:

| 단계 | 내용 | 예상 시간 (단일 GPU, RTX 3060 이상 가정) |
|---|---|---|
| Baseline forward-pass 평가 | 3 seed × 5 모델 × ~515 문장 | **약 5~15분** |
| 앙상블 집계 (3종) | CPU 연산 | **약 1~2분** |
| 확장 데이터 재학습 (15회) | 3 seed × 5 PLM × ~3K 문장 × 3 epoch | **약 2~4시간** |
| AIHub 포함 재학습 (15회) | ~8K 문장 포함 시 | **약 4~8시간** |

> emotion-v1 README: 단일 GPU 기준 모델당 약 30분 → 5모델 × 3 seed = 약 450분 (7.5시간) 최대

---

## 8. 통계 검증 계획 (McNemar's Test)

paper 워크스페이스 컨벤션(AC-2) 적용:

```python
from statsmodels.stats.contingency_tables import mcnemar
import numpy as np

def run_mcnemar(baseline_preds, proposed_preds, true_labels):
    """
    baseline: Soft Voting (기법 A)
    proposed: Per-emotion Weighted (기법 C)
    """
    b_correct = (baseline_preds == true_labels)
    p_correct  = (proposed_preds  == true_labels)

    both    = int((b_correct & p_correct).sum())
    only_b  = int((b_correct & ~p_correct).sum())
    only_p  = int((~b_correct & p_correct).sum())
    neither = int((~b_correct & ~p_correct).sum())

    table  = [[both, only_b], [only_p, neither]]
    result = mcnemar(table, exact=False, correction=True)
    return {
        "statistic": result.statistic,
        "p_value":   result.pvalue,
        "significant": result.pvalue < 0.05,
    }
```

**합격 기준 (AC-2 준용)**:
- 기법 C (Per-emotion-Weighted) vs 기법 A (Soft Voting) Macro-F1 차이 ≥ +1.0%p
- McNemar p < 0.05

---

## 9. 사용자 OK 게이트

실험을 단계별로 진행하기 위해 사용자 확인이 필요한 시점:

| 게이트 | 내용 | 확인 사항 |
|---|---|---|
| **[게이트 1]** | 데이터 확장 방법 채택 | Top-3 중 어느 방법을 Phase 1에서 실행할지 |
| **[게이트 2]** | Baseline 재현 결과 확인 | `eval_baseline.py` 실행 후 수치 공유, 결과 OK 후 앙상블 진행 |
| **[게이트 3]** | 확장 데이터 재학습 시작 | 15회 학습 시작 여부 (GPU 자원·시간 확인 후) |
| **[게이트 4]** | 앙상블 결과 확인 및 KG 태깅 적용 | 3종 비교 결과 공유, Per-emotion-Weighted 채택 여부 결정 |

---

## 10. 결과 저장 위치

| 파일 | 경로 |
|---|---|
| Baseline 재현 결과 | `experiments/baseline_results_n3.csv` |
| 감정별 F1 | `experiments/per_emotion_results_n3.csv` |
| 앙상블 비교 | `experiments/ensemble_compare_n3.csv` |
| McNemar 검증 | `experiments/mcnemar_results.csv` |
| τ ablation | `experiments/tau_ablation.csv` |
| 예측 파일 | `experiments/predictions/{model}_seed{s}.csv` |
