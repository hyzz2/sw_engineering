# [완료 보고] B 결정사항 Q5→Q1→Q2→Q3→Q4 자율 실행

- 에이전트: B_ml-kg-support-agent (parent context — sub-agent 권한 이슈로 직접 수행)
- 일자: 2026-05-09
- 관련 백로그: 3차 스프린트 P1 — B 결정사항 5종

## 무엇을 했는가

### Q5 — 6-class 변환 (label_code 99 중립 5건 제거)
- 입력: `/home/hj/research/lyrics_sentence_emotion.jsonl` (3,436)
- 출력: `data_expansion/v1/seed_6class.jsonl` (3,431)
- 라벨 분포: 0 분노 500 / 1 슬픔 531 / 2 불안 384 / 3 상처 478 / 4 당황 435 / 5 기쁨 1,103

### Q1 — Korean EDA (Wei & Zou 2019) 7.07배 증강
- 도구: koeda 0.0.4 (Okt 형태소 분석기)
- 기법: SR (synonym replacement), RI, RS, RD — alpha=0.1
- 클래스 균형: 소수 라벨일수록 더 많은 증강 (max 5x)
- 출력: `data_expansion/v2/seed_eda_expanded.jsonl` (24,246)
- 보고서: `data_expansion/v2/q1_eda_report.md`

### Q2 — Baseline 평가 (5 PLM × 3 seeds)
- 모델 가중치 위치: `paper/RQ1/models_singlestage/cond3/<model>/best_model/` (read-only)
- 라벨 매핑: paper RQ1 (0=기쁨, 1=당황, 2=분노, 3=불안, 4=상처, 5=슬픔) → B (0=분노, 1=슬픔, 2=불안, 3=상처, 4=당황, 5=기쁨), reorder=`[2, 5, 3, 4, 1, 0]`
- 결과 (Macro F1, 3 seeds 평균):
  - klue-roberta 0.855 ± 0.019 ★ 단일 best
  - koelectra 0.835 ± 0.032
  - kcbert 0.821 ± 0.027
  - klue-bert 0.740 ± 0.046
  - deberta-v3 0.713 ± 0.038
- 산출물: `experiments/baseline_results_n3.csv`, `experiments/per_emotion_results_n3.csv`, `experiments/predictions/<model>_seed<seed>.csv`

### Q3 — 앙상블 3종 비교 (RQ1 영감)
- 기법 A (Uniform Soft Voting): F1 0.858 ± 0.029
- 기법 B (Model-level Weighted, val F1 기반): 0.860 ± 0.028
- 기법 C (Per-Emotion-Weighted): **0.861 ± 0.028** ★ best (단일 best 대비 +0.6%p)
- McNemar 결과: `experiments/ensemble_results/seed{42,123,2024}/mcnemar.json`
- 산출물: `experiments/ensemble_results/summary.{csv,md}`

### Q4 — Pseudo-labeling (1차 — 편향 발견, 보강 필요)
- 무라벨 소스: `/home/hj/research/lyric/` (read-only) — melon_data만으로는 메타데이터뿐이라 lyric 전체로 확장
- 후보 문장: 5,000 (전체 312만 중 sampling)
- 앙상블: Uniform Soft Voting (Q3 best C로 교체 가능)
- 임계치: 0.8 → 통과 1,028 (20.6%)
- ⚠️ **편향**: 기쁨 927/1,028 = 92.5% — 가사 아닌 텍스트(영화 리뷰, 제품 후기, 트윗) 혼입 + 다수 클래스 쏠림
- 산출물: `data_expansion/v3/pseudo_labeled.jsonl`, `data_expansion/v3/q4_pseudo_label_report.md`

## 왜 했는가

- 사용자 결정: Q5(6-class 확정) → Q1(EDA 먼저) → Q2(즉시 평가) → Q3(기존 앙상블 먼저) → Q4(Pseudo-labeling 후 검증)
- /autopilot 모드로 자율 실행
- conda env `sw_eng` (사용자 명시) 안에서 모든 학습/평가 수행

## 결과/산출물 경로

```
B_ml-kg-support-agent/
├── data_expansion/
│   ├── v1/seed_6class.jsonl              [Q5]
│   ├── v2/seed_eda_expanded.jsonl        [Q1]
│   ├── v2/q1_eda_report.md
│   └── v3/pseudo_labeled.jsonl           [Q4]
│   └── v3/q4_pseudo_label_report.md
├── experiments/
│   ├── baseline_results_n3.csv           [Q2]
│   ├── per_emotion_results_n3.csv
│   ├── predictions/<model>_seed<seed>.csv  (15개)
│   └── ensemble_results/
│       ├── summary.{csv,md}              [Q3]
│       └── seed{42,123,2024}/predictions.csv
│       └── seed{42,123,2024}/mcnemar.json
└── completed/2026-05-09_q1q2q3q4q5_execution.md
```

## 다음 작업 / 의존 관계

### B 후속 (P1)
- Q4 보강: 가사 전용 소스만 사용 (`lyric/code/lyrics.csv`, `lyric/previous_csv/lyrics_analyzed_final.csv`), 라벨별 차등 임계치
- Q3 best (C Per-emotion) 앙상블을 pseudo_label.py에 적용
- 자동 태깅 → A의 KG에 트리플 형태로 인계 (`A_kg-agent/ontology/auto_tagged_v0.ttl`)

### A 인계 (KG 통합)
- B의 best 앙상블 결과 + LyricsTheme 매핑 → `<song> ms:hasMood msd:mood_X` + `<song> ms:hasLyricsTheme msd:theme_X` 트리플 자동 생성
- Mood 매핑 옵션 (e) 채택 시 LyricsTheme 별도 분류기 필요

### PM 인계
- TODO_LIST.md 갱신 (Q1~Q4 완료 표기)
- 4차 스프린트에서 Q4 보강 + 자동 태깅 → KG 통합을 P1으로 등록

## 사용자에게 필요한 결정

1. Q4 보강 방법: 가사 전용 소스 + 라벨별 차등 임계치 OK?
2. Q3 best (C) 앙상블을 자동 태깅 모델로 확정?
3. 자동 태깅 → KG 인계 시점 (지금 / 4차 스프린트)?
