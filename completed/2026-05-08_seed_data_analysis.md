# [완료 보고] 시드 데이터 통계 분석 (P1)

- 에이전트: B_ml-kg-support
- 일자: 2026-05-08
- 관련 백로그/스프린트: P1, 3rd Sprint

---

## 무엇을 했는가

- `lyrics_sentence_emotion.jsonl` (3,436문장, 7개 라벨) 통계 분석 스크립트 작성 및 실행
- 라벨별 분포·문장 길이(글자/토큰)·출처·연도·아티스트 통계를 `stats.json`으로 저장
- 통계 보고서(`statistics_report.md`): 라벨 분포표·ASCII 막대 그래프·라벨별 샘플 5개·클래스 불균형 분석·해소 전략 작성
- 라벨링 가이드라인 v1(`guideline.md`): 7개 라벨 정의, 복합 감정·반어법·메타포 처리 규칙, Cohen's Kappa IAA 측정 절차 작성
- 데이터 확장 출처 후보(`SOURCES.md`): AI Hub 감성 대화 말뭉치(27만 문장, 라벨 매핑 초안 포함), KOSAC, NSMC, Melon 가사, 팀 내부 lyric/ 정리. Spotify API 금지 명시.

---

## 핵심 통계 요약

| 항목 | 값 |
|---|---|
| 총 문장 수 | **3,436문장** |
| 라벨 종류 | **7개** (기쁨·슬픔·분노·상처·당황·불안·중립) |
| 최다 라벨 | **기쁨** 1,103건 (32.1%) |
| 최소 라벨 | **중립** 5건 (0.1%) |
| 불균형 비율 | 최다/최소 = **220.6 : 1** (중립 제외 시 2.87 : 1) |
| 평균 문장 길이 | **28.57자** / **8.02토큰** |

---

## 왜 했는가 (목적/근거)

- 모델 학습 전 데이터 품질·분포 파악이 필수 (SKILL.md S1, 백로그 P1)
- 클래스 불균형 조기 식별 → 증강 전략(oversampling/class weight)을 미리 설계
- 라벨링 가이드라인이 없으면 데이터 확장 시 라벨 불일치 발생 → IAA 절차 포함해 일관성 확보

---

## 결과/산출물 경로

- `B_ml-kg-support-agent/data_expansion/v1/scripts/analyze_seed.py` — 분석 스크립트
- `B_ml-kg-support-agent/data_expansion/v1/stats.json` — 원시 통계 덤프
- `B_ml-kg-support-agent/data_expansion/v1/statistics_report.md` — 한국어 통계 보고서
- `B_ml-kg-support-agent/data_expansion/v1/guideline.md` — 라벨링 가이드라인 v1
- `B_ml-kg-support-agent/data_expansion/v1/SOURCES.md` — 데이터 확장 출처 후보
- `B_ml-kg-support-agent/completed/2026-05-08_seed_data_analysis.md` — 이 완료 보고

---

## 다음 작업 / 의존 관계

- **B 자체**: AI Hub 감성 대화 말뭉치 라벨 매핑 후 데이터 통합 (Phase 2), 베이스라인 모델(KoBERT) 학습 실험
- **PM 인계**: 본 완료 보고를 `pm-agent/TODO_LIST.md`에 P1 완료로 반영 요청
- **A 에이전트**: 라벨 체계(기쁨·슬픔·분노·상처·당황·불안)가 KG의 `ms:hasMood` 택소노미와 매핑되어야 함 → A와 스키마 합의 필요 (다음 스프린트)
