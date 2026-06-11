# 데이터 확장 계획 v2

> **작성자**: B_ml-kg-support-agent  
> **작성일**: 2026-05-08  
> **현황**: 시드 데이터 3,436문장 (중립 제거 후 6-class 3,431문장)  
> **목표**: 고품질 확장 데이터로 Macro-F1 향상 및 클래스 불균형 완화  
> **제약**: Spotify API 사용 절대 금지 / 저작권 안전 범위 준수

---

## 1. 현황 요약 (v1/statistics_report.md 기반)

| 라벨 | 현재 건수 | 비율 | 주요 이슈 |
|---|---:|---:|---|
| 기쁨 | 1,103 | 32.1% | 과다 — 편향 주도 |
| 슬픔 | 531 | 15.5% | 보통 |
| 분노 | 500 | 14.6% | 보통 |
| 상처 | 478 | 13.9% | 부족 (F1 최저 0.64) |
| 당황 | 435 | 12.7% | 부족 |
| 불안 | 384 | 11.2% | 부족 (F1 낮음 0.67) |
| 중립 | 5 | 0.1% | 제거 예정 |

핵심 문제: 기쁨/불안 불균형 비율 2.87:1, 상처·불안·당황 F1 < 0.68

---

## 2. 확장 방법 7종 비교표

| # | 방법 | 기대 증가량 | 비용 | 라벨 노이즈 위험 | 라이선스 | 기술 난이도 | 권장도 | 우선순위 |
|---|---|---|---|---|---|---|---|---|
| 1 | **AIHub 감성대화 코퍼스** | +최대 27만 문장 (필터 후 ~5천) | 중 (다운로드 완료) | 중 (대화↔가사 도메인 차이) | 비상업 연구 OK | ★★☆☆☆ | ★★★★★ | **P1** |
| 2 | **EDA (Easy Data Augmentation)** | +500~1,500문장 | 낮음 | 낮음~중 | 없음 | ★☆☆☆☆ | ★★★★☆ | **P1** |
| 3 | **Pseudo-labeling (Melon 가사)** | +수천~수만 문장 | 중 | 중~높음 | Melon 이용약관 확인 필요 | ★★★☆☆ | ★★★☆☆ | **P2** |
| 4 | **Back-translation (KO→EN→KO)** | +500~1,000문장 | 중 | 중 (의미 변형) | 없음 | ★★☆☆☆ | ★★★☆☆ | **P2** |
| 5 | **LLM-assisted labeling** | +500~2,000문장 | 높음 (API 비용) | 중 (사람 검수 필수) | 생성 텍스트 라이선스 검토 | ★★☆☆☆ | ★★☆☆☆ | **P2** |
| 6 | **Lexicon 기반 확장 (KOSAC/KNU)** | +200~500문장 | 낮음 | 중~높음 (단어→문장 비약) | 연구용 OK | ★★☆☆☆ | ★★☆☆☆ | **P3** |
| 7 | **Active Learning** | 라벨링 효율 2~3배 향상 | 높음 (라벨러 필요) | 낮음 | 없음 | ★★★★☆ | ★★☆☆☆ | **P3** |
| 8 | **Cross-lingual (영어 가사 번역)** | +300~800문장 | 중 | 높음 (번역 품질) | 영어 데이터셋 라이선스 | ★★★☆☆ | ★☆☆☆☆ | **P3** |

---

## 3. 방법별 상세 설명

### 방법 1 — AIHub 감성대화 코퍼스 (P1, ★★★★★ 권장)

**기대 효과**: 대규모 고품질 라벨 데이터. emotion-v1 Two-Stage Training의 Stage 2에서 이미 사용 검증됨.

**현황**: `paper/RQ4/data/aihub_conversation_train.json` (~42MB, ~58K문장) 이미 복사 완료.

**적용 방식**:
- 6감정 라벨이 가사 도메인과 동일 체계 (paper/RQ4/AGENTS.md 확인: "라벨은 이미 6감정으로 정렬됨")
- 전체 사용 시 도메인 불균형 위험 → **도메인 필터링 후 서브샘플링** 권장
- 필터링 기준: 길이 5~85자 (가사 문장 범위), 감정 신뢰도 점수 상위 30%
- 예상 통과량: 전체 58K × 30% × 도메인 보정 ≈ **5,000~8,000문장**

**노이즈 관리**: 대화 도메인이므로 직접 가사 도메인 학습에 사용하기보다 **Stage 2 보조 데이터**로 사용하고, 가사 도메인 직접 라벨은 시드 데이터 품질 유지.

**라이선스**: AIHub 비상업 연구 목적 허용. 출처 명기 필수.

```python
# 필터링 예시 (골격)
import json, re

def filter_aihub(path, min_len=5, max_len=85, label_map=None):
    """AIHub JSON → 가사 도메인 유사 문장 필터링"""
    results = []
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    for item in data:
        text = item.get("사람문장1", "")
        label = item.get("감정대분류", "")
        if label_map and label not in label_map:
            continue
        text = text.strip()
        if min_len <= len(text) <= max_len:
            results.append({"sentence": text, "emotion": label})
    return results
```

---

### 방법 2 — EDA: Easy Data Augmentation (P1, ★★★★☆ 권장)

**기대 효과**: 소수 클래스(불안·당황·상처) 각 +100~300문장. 비용 거의 없음.

**4가지 연산**:
| 연산 | 설명 | 가사 적합성 |
|---|---|---|
| SR (Synonym Replace) | 단어 → 동의어 교체 | 중 (가사 어휘 특수성) |
| RI (Random Insert) | 랜덤 위치에 동의어 삽입 | 낮음 (리듬 깨짐) |
| RS (Random Swap) | 단어 위치 교환 | 낮음 |
| RD (Random Delete) | 랜덤 단어 삭제 | 중 |

**가사 도메인 권장**: SR만 적용 (동의어 사전: KorNLI/Korean WordNet), 증강 비율 α=0.1~0.2

**대상 클래스**: 불안(384→+200), 당황(435→+150), 상처(478→+100) 우선

```python
# 참조: nlpaug 또는 직접 구현
# pip install nlpaug konlpy
import nlpaug.augmenter.word as naw
aug = naw.SynonymAug(aug_src='wordnet', lang='kor', aug_p=0.1)
augmented = aug.augment(text)
```

---

### 방법 3 — Pseudo-labeling (P2, ★★★☆☆)

**기대 효과**: Melon 무라벨 가사(`/home/hj/research/lyric/melon_data/`)에 baseline 모델로 자동 라벨링.

**적용 방식**:
1. baseline 모델(Soft Voting 앙상블) confidence ≥ 0.85 문장만 채택
2. 채택률 추정: 전체 문장의 30~40% (confidence 임계값에 따라)
3. 사람 샘플 검수 (100건 랜덤 샘플로 정확도 추정)

**위험**: 모델 편향 증폭(확증 편향). confidence 임계값을 0.90 이상으로 보수적 설정 권장.

**라이선스**: Melon 이용약관 검토 필요. 직접 크롤링이면 연구 목적 fair use 해당 여부 불명확 → **사용 전 법적 검토 필수**.

---

### 방법 4 — Back-translation KO→EN→KO (P2, ★★★☆☆)

**기대 효과**: 의미 보존 패러프레이즈 생성. 소수 클래스 +200~500문장.

**도구**: `googletrans`, `papago API`, 또는 Helsinki-NLP 오픈소스 번역 모델

**위험**: 
- 가사 특유 압운·리듬 완전 손실
- 감정 뉘앙스 변형 (특히 불안·상처 미묘한 표현)
- 영어 외래어가 많은 가사에서 역번역 시 이중 외래어 발생

**권장 사용처**: 슬픔·기쁨처럼 감정 표현이 명확한 클래스에 한정.

---

### 방법 5 — LLM-assisted Labeling (P2, ★★☆☆☆)

**기대 효과**: 새 문장 생성 또는 기존 미라벨 데이터 라벨링 가속.

**방식**:
- 라벨링 가이드라인(`data_expansion/v1/guideline.md`)을 시스템 프롬프트로 제공
- 감정별 예시 5개씩 few-shot 포함
- 출력: `{"sentence": "...", "emotion": "불안", "confidence": 0.9}`
- 사람 검수: LLM 결과의 20% 샘플링 검수

**비용**: Claude API 기준 1,000문장 ≈ $1~3 (입력 길이에 따라)

**주의**: Spotify API 사용 금지 (CLAUDE.md). Melon/MusicBrainz 메타데이터 활용은 허용.

---

### 방법 6 — Lexicon 기반 확장 KOSAC/KNU (P3, ★★☆☆☆)

**기대 효과**: 한국어 감성 사전(KNU, KOSAC)의 감정 단어를 가사 문장에 삽입해 새 문장 생성.

**도구**:
- KNU 한국어 감성사전: https://github.com/park1200656/KnuSentiLex
- KOSAC: https://github.com/bab2min/KOSAC

**한계**: 단어 단위 감성 → 문장 단위 감정 전이가 불완전. 가사 문체와 맞지 않는 문장 생성 위험.

---

### 방법 7 — Active Learning (P3, ★★☆☆☆)

**기대 효과**: 라벨링 효율 2~3배 향상. 모델이 불확실한 샘플 우선 라벨링.

**방식**:
- 현재 모델로 무라벨 가사 추론 → Entropy/Margin sampling으로 상위 N개 선별
- 라벨러가 선별된 샘플만 라벨링 → 재학습 → 반복

**한계**: 라벨러 가용성 필요. 현재 팀 환경에서는 구현 복잡도 대비 효과 불확실.

---

### 방법 8 — Cross-lingual 영어 가사 번역 (P3, ★☆☆☆☆)

**기대 효과**: EmoLex 기반 영어 가사 감정 데이터를 번역해 사용.

**한계**: 영어→한국어 번역 품질, 가사 도메인 특수성, 라이선스 불명확. 현재 단계에서는 우선순위 낮음.

---

## 4. 권장 Top-3 및 실행 로드맵

### Top-3 추천

| 순위 | 방법 | 이유 |
|---|---|---|
| **1위** | AIHub 감성대화 필터링 (방법 1) | 이미 데이터 확보, 검증된 6라벨 체계, 대용량 |
| **2위** | EDA — SR 위주 (방법 2) | 비용 0, 즉시 적용, 소수 클래스 타깃 가능 |
| **3위** | Pseudo-labeling (방법 3) | Melon 가사 활용, 가사 도메인 유지, 라이선스 확인 후 |

### 실행 로드맵

```
Phase 1 (즉시): EDA — 불안·당황·상처 각 +100~200문장 증강
                → dataset_v2_eda.jsonl 생성
                → baseline 재평가 비교

Phase 2 (사용자 OK 후): AIHub 필터링 통합
                → 길이 5~85자 + confidence 상위 30% 필터
                → dataset_v2_aihub.jsonl 생성 (~5K)
                → Two-Stage Stage 2 데이터로 활용

Phase 3 (라이선스 확인 후): Pseudo-labeling
                → confidence ≥ 0.90 Melon 가사
                → 100건 사람 검수 후 채택 여부 결정
```

---

## 5. 라이선스 기록 (SOURCES.md 사전 정리)

| 데이터 | 출처 | 라이선스 | 상업 사용 | 비고 |
|---|---|---|---|---|
| lyrics_sentence_emotion.jsonl | 자체 수집·라벨링 | 내부 | N/A | 시드 데이터 |
| AIHub 감성대화 말뭉치 | aihub.or.kr | 비상업 연구 | 불가 | 출처 명기 필수 |
| KNU SentiLex | park1200656/KnuSentiLex | CC BY-NC | 불가 | |
| KOSAC | bab2min/KOSAC | Apache 2.0 | 가능 | |
| Melon 가사 | melon.com | 크롤링 시 이용약관 검토 | 불가 | 법적 검토 필수 |
| EDA 생성 데이터 | 자체 변환 | 원본 라이선스 계승 | N/A | |

---

## 6. 클래스 불균형 추가 전략

데이터 확장과 병행해 학습 시 다음 기법 적용 권장:

```python
# 클래스 가중치 자동 계산
from sklearn.utils.class_weight import compute_class_weight
import numpy as np

weights = compute_class_weight(
    class_weight='balanced',
    classes=np.unique(y_train),
    y=y_train
)
# → CrossEntropyLoss(weight=torch.tensor(weights, dtype=torch.float).to(device))
```

목표 분포 (Phase 2 이후):

| 라벨 | 현재 | 목표 | 확장 방법 |
|---|---:|---:|---|
| 기쁨 | 1,103 | 800~1,000 (undersampling) | Cluster-based undersampling |
| 슬픔 | 531 | 600~700 | EDA |
| 분노 | 500 | 600~700 | EDA |
| 상처 | 478 | 650~800 | EDA + AIHub 필터 |
| 당황 | 435 | 650~800 | EDA + AIHub 필터 |
| 불안 | 384 | 650~800 | EDA + AIHub 필터 |
