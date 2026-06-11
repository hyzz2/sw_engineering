# 베이스라인 모델 재현 평가 계획

> **작성자**: B_ml-kg-support-agent  
> **작성일**: 2026-05-08  
> **목적**: emotion-v1 / model 워크스페이스의 5 PLM 체크포인트를 B의 시드 데이터(3,436문장, 7라벨)로 재현 평가하고, 다중 시드 기준 baseline 수치를 확정한다.

---

## 1. 체크포인트 위치 (read-only)

| 모델 | 경로 | 비고 |
|---|---|---|
| KLUE-BERT | `/home/hj/research/emotion-v1/models/klue-bert/` | best_model 포함 |
| KLUE-RoBERTa | `/home/hj/research/emotion-v1/models/klue-roberta/` | 단일 시드 최고 성능 |
| KcBERT | `/home/hj/research/emotion-v1/models/kcbert/` | |
| KoELECTRA | `/home/hj/research/emotion-v1/models/koelectra/` | |
| DeBERTa-v3 | `/home/hj/research/emotion-v1/models/deberta-v3/` | |

- 학습 스크립트 참조 (read-only): `/home/hj/research/emotion-v1/src/train_models_twostage.py`
- 평가 스크립트 참조 (read-only): `/home/hj/research/emotion-v1/src/evaluate_all_models.py`
- 앙상블 스크립트 참조 (read-only): `/home/hj/research/emotion-v1/src/ensemble.py`
- 기존 테스트셋 (read-only): `/home/hj/research/emotion-v1/src/data_test.csv` (1,328 샘플)

---

## 2. 기존 baseline 수치 (단일 시드 42, emotion-v1/EVALUATION_REPORT.md 인용)

### 2.1 개별 모델

| 모델 | Accuracy | F1 Macro | F1 Weighted |
|---|---|---|---|
| KLUE-BERT | 73.81% | 71.57% | 73.83% |
| KLUE-RoBERTa | 73.60% | 71.00% | 73.42% |
| KcBERT | 71.17% | 69.00% | 71.58% |
| KoELECTRA | 73.09% | 70.84% | 73.24% |
| DeBERTa-v3 | 71.54% | 69.18% | 71.78% |

> 출처: `/home/hj/research/emotion-v1/per_model_stats.csv` (실측값, condition=1, seed=42)

### 2.2 앙상블 (단일 시드 42)

| 앙상블 기법 | Accuracy | F1 Macro | F1 Weighted |
|---|---|---|---|
| Hard Voting | 74.50% | 72.26% | 74.57% |
| **Soft Voting** | **74.76%** | **72.61%** | **74.88%** |
| Weighted Voting | 74.70% | 72.55% | 74.82% |

> 출처: `/home/hj/research/emotion-v1/ensemble_stats.csv`

### 2.3 감정별 최우수 모델 (단일 시드, per_emotion_stats.csv 기준)

| 감정 | 최우수 모델 | F1 |
|---|---|---|
| 기쁨 | KLUE-RoBERTa | 0.883 |
| 당황 | KLUE-RoBERTa | 0.655 |
| 분노 | KoELECTRA | 0.767 |
| 불안 | KLUE-BERT | 0.664 |
| 상처 | KLUE-BERT | 0.632 |
| 슬픔 | KLUE-BERT | 0.716 |

> → 감정별 최우수 모델이 상이함: 감정별 차등 가중 앙상블의 정당성 근거.

**주의**: 위 수치는 단일 시드(42) + emotion-v1의 원래 train/test split 기준.  
B 자체 데이터로 재평가 시 수치는 달라질 수 있음 — 아래 §3 분할 전략 참조.

---

## 3. 평가 데이터 — B 시드 데이터 분할 전략

### 3.1 데이터 현황 (v1/statistics_report.md 기준)

| 항목 | 값 |
|---|---|
| 총 문장 수 | 3,436 |
| 라벨 | 7개 (기쁨·슬픔·분노·상처·당황·불안·중립) |
| 중립 | 5건 (0.1%) — 극소수 |

### 3.2 전처리 결정

**중립(label_code=99) 5건 제거** → **6-class, 3,431문장**으로 baseline 평가 진행.  
근거: 5건으로는 학습·평가 모두 불가능하며 emotion-v1의 라벨 체계(6감정)와 정합.

### 3.3 Train / Val / Test 분할

| 분할 | 비율 | 예상 규모 |
|---|---|---|
| Train | 70% | ~2,402문장 |
| Val | 15% | ~515문장 |
| Test | 15% | ~515문장 |

**Stratified split** (클래스 비율 유지) 사용. 시드별로 동일 split 재사용.

```python
from sklearn.model_selection import train_test_split

# 중립 제거
df = df[df['label_code'] != 99].reset_index(drop=True)

# stratified split (seed 고정)
train_df, temp_df = train_test_split(df, test_size=0.30, stratify=df['label_code'], random_state=SEED)
val_df, test_df   = train_test_split(temp_df, test_size=0.50, stratify=temp_df['label_code'], random_state=SEED)
```

**다중 시드**: 42, 123, 2024 — 각 시드로 split을 새로 생성 (data variance 측정).

---

## 4. 평가 메트릭

| 메트릭 | 구현 | 비고 |
|---|---|---|
| Macro-F1 | `f1_score(..., average='macro')` | 클래스 불균형 보정, 핵심 지표 |
| Accuracy | `accuracy_score(...)` | 보조 지표 |
| Per-class Precision/Recall/F1 | `classification_report(...)` | 감정별 분석 |
| Confusion Matrix | `confusion_matrix(...)` | 혼동 패턴 시각화 |
| MCC | `matthews_corrcoef(...)` | 불균형 데이터 강건 지표 |

**다중 시드 집계**: 3 seed × 5 모델 → 각 메트릭의 mean ± std 보고.  
paper 워크스페이스 컨벤션(AC-1) 준수: `accuracy_std > 0` 검증 포함.

---

## 5. 평가 스크립트 골격

> **위치**: `experiments/scripts/eval_baseline.py`  
> **실행은 사용자 OK 후 별도 진행 — 본 파일은 계획 단계 산출물**

```python
"""
eval_baseline.py  —  B_ml-kg-support-agent baseline 재현 평가 스크립트 골격
실행 전 확인사항:
  1. emotion-v1 venv 활성화: source /home/hj/research/emotion-v1/venv/bin/activate
  2. 데이터 경로: /home/hj/research/lyrics_sentence_emotion.jsonl (read-only)
  3. 모델 경로: /home/hj/research/emotion-v1/models/{model}/ (read-only)
"""

import json
import argparse
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, f1_score, classification_report,
    confusion_matrix, matthews_corrcoef
)
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

# ── 설정 ────────────────────────────────────────────────────────────────────
SEEDS       = [42, 123, 2024]
DATA_PATH   = Path("/home/hj/research/lyrics_sentence_emotion.jsonl")
MODELS_DIR  = Path("/home/hj/research/emotion-v1/models")
OUTPUT_DIR  = Path("/home/hj/research/sw_engineering/B_ml-kg-support-agent/experiments")
LABEL_MAP   = {0: "분노", 1: "슬픔", 2: "불안", 3: "상처", 4: "당황", 5: "기쁨"}
DEVICE      = "cuda" if torch.cuda.is_available() else "cpu"

MODEL_NAMES = ["klue-bert", "klue-roberta", "kcbert", "koelectra", "deberta-v3"]

def load_data(path: Path) -> pd.DataFrame:
    rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    df = pd.DataFrame(rows)
    # 중립(label_code=99) 제거
    df = df[df["label_code"] != 99].reset_index(drop=True)
    return df

def split_data(df: pd.DataFrame, seed: int):
    train, temp = train_test_split(df, test_size=0.30, stratify=df["label_code"], random_state=seed)
    val, test   = train_test_split(temp, test_size=0.50, stratify=temp["label_code"], random_state=seed)
    return train, val, test

def evaluate_model(model_name: str, test_df: pd.DataFrame, seed: int) -> dict:
    model_path = MODELS_DIR / model_name
    tokenizer  = AutoTokenizer.from_pretrained(str(model_path))
    model      = AutoModelForSequenceClassification.from_pretrained(str(model_path)).to(DEVICE)
    model.eval()

    texts  = test_df["sentence"].tolist()
    labels = test_df["label_code"].tolist()
    preds  = []

    batch_size = 32
    with torch.no_grad():
        for i in range(0, len(texts), batch_size):
            batch = tokenizer(
                texts[i:i+batch_size],
                padding=True, truncation=True, max_length=256, return_tensors="pt"
            ).to(DEVICE)
            logits = model(**batch).logits
            preds.extend(logits.argmax(-1).cpu().tolist())

    return {
        "model": model_name,
        "seed": seed,
        "accuracy": accuracy_score(labels, preds),
        "f1_macro": f1_score(labels, preds, average="macro"),
        "f1_weighted": f1_score(labels, preds, average="weighted"),
        "mcc": matthews_corrcoef(labels, preds),
        "report": classification_report(labels, preds, target_names=list(LABEL_MAP.values())),
        "confusion_matrix": confusion_matrix(labels, preds).tolist(),
        "predictions": preds,
        "true_labels": labels,
    }

def main():
    df = load_data(DATA_PATH)
    all_results = []

    for seed in SEEDS:
        _, _, test_df = split_data(df, seed)
        for model_name in MODEL_NAMES:
            print(f"[seed={seed}] Evaluating {model_name} ...")
            result = evaluate_model(model_name, test_df, seed)
            all_results.append(result)
            print(f"  -> F1 Macro: {result['f1_macro']:.4f}, Acc: {result['accuracy']:.4f}")

    # 다중 시드 집계
    agg = {}
    for r in all_results:
        key = r["model"]
        if key not in agg:
            agg[key] = {"f1_macro": [], "accuracy": [], "f1_weighted": [], "mcc": []}
        agg[key]["f1_macro"].append(r["f1_macro"])
        agg[key]["accuracy"].append(r["accuracy"])
        agg[key]["f1_weighted"].append(r["f1_weighted"])
        agg[key]["mcc"].append(r["mcc"])

    summary_rows = []
    for model_name, metrics in agg.items():
        summary_rows.append({
            "model": model_name,
            "f1_macro_mean": np.mean(metrics["f1_macro"]),
            "f1_macro_std":  np.std(metrics["f1_macro"]),
            "accuracy_mean": np.mean(metrics["accuracy"]),
            "accuracy_std":  np.std(metrics["accuracy"]),
            "f1_weighted_mean": np.mean(metrics["f1_weighted"]),
            "f1_weighted_std":  np.std(metrics["f1_weighted"]),
            "mcc_mean": np.mean(metrics["mcc"]),
            "seed_n": len(metrics["f1_macro"]),
        })

    summary_df = pd.DataFrame(summary_rows)
    out_path   = OUTPUT_DIR / "baseline_results_n3.csv"
    summary_df.to_csv(out_path, index=False)
    print(f"\n[완료] 결과 저장: {out_path}")
    print(summary_df[["model","f1_macro_mean","f1_macro_std","accuracy_mean"]].to_string(index=False))

    # AC-1 검증
    assert summary_df["seed_n"].min() >= 3, "AC-1 위반: seed 개수 부족"
    assert summary_df["f1_macro_std"].max() > 0, "AC-1 경고: std=0 (단일 시드와 동일)"

if __name__ == "__main__":
    main()
```

### 실행 명령어 (사용자 OK 후)

```bash
source /home/hj/research/emotion-v1/venv/bin/activate
cd /home/hj/research/sw_engineering/B_ml-kg-support-agent
python experiments/scripts/eval_baseline.py \
    2>&1 | tee experiments/logs/$(date +%Y%m%d_%H%M%S)_baseline_eval.log
```

---

## 6. 예상 baseline 수치

> 단일 시드(42) 실측값(`emotion-v1/per_model_stats.csv`)을 기준으로 추정.  
> B 시드 데이터(3,431문장 중 ~515문장 test)는 원래 test(1,328)와 다르므로 수치 변동 예상.

| 모델 | 예상 F1 Macro (단일 시드 참고) | 비고 |
|---|---|---|
| KLUE-BERT | ~0.716 ± 0.01 | emotion-v1 실측 0.7157 |
| KLUE-RoBERTa | ~0.710 ± 0.01 | emotion-v1 실측 0.7100 |
| KcBERT | ~0.690 ± 0.01 | emotion-v1 실측 0.6900 |
| KoELECTRA | ~0.708 ± 0.01 | emotion-v1 실측 0.7084 |
| DeBERTa-v3 | ~0.692 ± 0.01 | emotion-v1 실측 0.6918 |
| Soft Voting 앙상블 | **~0.726 ± 0.01** | emotion-v1 실측 0.7261 |

> std는 다중 시드(42, 123, 2024) 실행 후 확정.  
> 클래스 불균형(기쁨 32.1%)으로 인해 macro-F1이 accuracy보다 보수적으로 나올 것으로 예상.

---

## 7. 평가 일정 및 게이트

| 단계 | 조건 | 산출물 |
|---|---|---|
| **[게이트 1]** 사용자 OK | 데이터 분할 전략·스크립트 골격 확인 | 본 계획서 |
| 평가 실행 | `eval_baseline.py` 실행 (3 seed × 5 모델 = 15회 forward) | `experiments/baseline_results_n3.csv` |
| **[게이트 2]** 사용자 OK | baseline 수치 확인 후 앙상블 실험 진행 여부 결정 | |
| 앙상블 평가 | Hard/Soft/Weighted/Per-emotion-Weighted 4종 비교 | `experiments/ensemble_results_n3.csv` |
