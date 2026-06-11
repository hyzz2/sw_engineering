# [완료 보고] 베이스라인 평가 계획 + 데이터 확장 + 앙상블 3종 계획

- 에이전트: B_ml-kg-support-agent
- 일자: 2026-05-08
- 관련 백로그/스프린트: P1 (기존 model/emotion-v1 베이스라인 재현 평가), P1 (데이터 확장), P2 (앙상블 실험)

---

## 무엇을 했는가

1. **참조 문서 분석** (read-only)
   - `emotion-v1/EVALUATION_REPORT.md`, `emotion-v1/per_model_stats.csv`, `emotion-v1/per_emotion_stats.csv`, `emotion-v1/ensemble_stats.csv`
   - `paper/RQ1/AGENTS.md`, `paper/RQ1/skill.md` — 앙상블 3종 기법 식별
   - `paper/RQ4/AGENTS.md` — AIHub 감성대화 도메인 비교 정보
   - `data_expansion/v1/statistics_report.md` — 시드 데이터 현황

2. **계획 문서 3종 작성**
   - `experiments/baseline_evaluation_plan.md` — 5 PLM 재현 평가 계획
   - `data_expansion/v2/expansion_plan.md` — 데이터 확장 8가지 방법 비교
   - `experiments/ensemble_3way_plan.md` — RQ1 앙상블 3종 기법 적용 계획

3. **평가 스크립트 골격 작성**
   - `experiments/scripts/eval_baseline.py` — 3 seed × 5 모델 forward-pass 평가 (실행 안 함)

---

## 왜 했는가 (목적/근거)

- Moodia KG 자동 태깅(HAS_MOOD)의 품질을 높이기 위해 감정 분류 모델 성능 향상이 필요.
- 현재 시드 데이터(3,436문장)는 클래스 불균형(기쁨 32.1%, 불안 11.2%)이 있어 데이터 확장 전략 수립이 필요.
- paper/RQ1의 앙상블 연구에서 Per-emotion-Weighted 기법이 Soft Voting 대비 +1.0%p 이상 향상을 목표로 하므로 Moodia에 동일 기법 적용 가능성을 계획 단계에서 확립.

---

## 결과/산출물 경로

| 파일 | 설명 |
|---|---|
| `experiments/baseline_evaluation_plan.md` | 5 PLM 체크포인트 위치, 분할 전략, 메트릭, 예상 수치, 평가 게이트 |
| `experiments/scripts/eval_baseline.py` | 평가 스크립트 골격 (3 seed × 5 모델, AC-1 검증 포함) |
| `data_expansion/v2/expansion_plan.md` | 8종 방법 비교표 + Top-3 추천 + 실행 로드맵 + 라이선스 기록 |
| `experiments/ensemble_3way_plan.md` | 앙상블 3종 수식·구현 + Moodia 적용 수정점 + 사용자 게이트 4단계 |

---

## 핵심 발견 3가지

### 발견 1 — RQ1의 앙상블 3종 기법
paper/RQ1은 가중치 구성을 기준으로 3종으로 분류된다:
- **기법 A (Uniform Soft Voting)**: 균등 가중, w_m = 1/M
- **기법 B (Model-level Weighted)**: 검증세트 F1 기반 모델별 가중, w_m = softmax(F1_m / τ)
- **기법 C (Per-emotion Weighted)**: 감정별 차등 가중, w_{m,e} = softmax(F1_{m,e} / τ)

목표: 기법 C가 기법 A 대비 macro-F1 +1.0%p 이상, McNemar p < 0.05 (AC-2).

### 발견 2 — 가장 권장하는 데이터 확장
**Top-1: AIHub 감성대화 필터링** — 이미 데이터 확보(58K문장, paper/RQ4), 6감정 라벨 체계 동일, 필터링 후 5~8K 가사 유사 문장 추출 가능. 비용 거의 없음.  
**Top-2: EDA (SR 위주)** — 즉시 적용 가능, 소수 클래스(불안·당황·상처) 각 +100~200문장.

### 발견 3 — 예상 baseline F1
단일 시드(42) 실측 기준(`emotion-v1/per_model_stats.csv`):
- 최고 단일 모델: **KLUE-BERT F1 Macro 71.57%** (emotion-v1 데이터 기준)
- Soft Voting 앙상블: **72.61%** (emotion-v1 테스트셋 1,328문장 기준)
- B 시드 데이터(3,431문장 중 ~515 test)로 재평가 시 수치 변동 예상 (다중 시드 std 확보 후 확정)

---

## 다음 작업 / 의존 관계

### 사용자 결정이 필요한 질문 (게이트)

**Q1. 데이터 확장 채택 방법**: Phase 1에서 EDA(즉시 가능)와 AIHub 필터링 중 어느 것부터 시작할까요? 또는 둘 다 병행할까요?

**Q2. Baseline 평가 실행 시점**: `eval_baseline.py` 실행을 지금 진행할까요? (GPU 자원·시간 5~15분 소요)

**Q3. 확장 데이터 재학습 여부**: Phase 2 이후 15회 재학습(2~4시간)을 진행할까요, 아니면 기존 체크포인트로만 앙상블 실험을 먼저 볼까요?

**Q4. Melon 가사 Pseudo-labeling**: 라이선스 이슈 검토 후 진행 여부를 결정해주세요.

**Q5. 감정 체계 확정**: 중립(5건) 제거 후 6-class로 확정할까요, 아니면 중립 데이터를 추가 수집해 7-class로 유지할까요?

### PM 인계 사항
- 이번 산출물은 **계획·설계 단계** 완료.
- 실제 평가·학습 실행은 사용자 OK(Q1~Q5) 후 별도 작업으로 진행.
- A 에이전트와 KG 트리플 출력 형식(`ms:hasMood`, confidence 임계값 0.70) 사전 합의 필요.
