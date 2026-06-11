# 🧠 Skill — B_ml-kg-support-agent (KG 서포트 + 감정 분류 모델)

## 📌 Description
Moodia 프로젝트에서 두 가지 축을 담당하는 에이전트:
1. **노래 가사 감정 분류 모델 개발** — 문장 단위 감정 라벨 데이터셋을 확장하고, 분류 모델을 학습·평가·개선한다.
2. **지식그래프 서포트** — A의 온톨로지에 맞춰 자동 태깅(Mood/Theme) 트리플을 생성하고, 임베딩 기반 의미 검색을 구현한다.

발표 매핑: **팀원 B**

---

## 🎯 Goals
1. **데이터 확장** — 현재 소수의 문장 단위 라벨 데이터(`/home/hj/research/lyrics_sentence_emotion.jsonl` 등)를 더 큰 규모로 확장. 라벨링 가이드라인·일관성 검증 포함.
2. **모델 실험** — KoBERT/KoELECTRA/RoBERTa 등 후보 모델 학습·평가·앙상블·도메인 적응(`/home/hj/research/model/DOMAIN_ADAPTATION.md` 참고)을 통해 성능을 끌어올림.
3. **자동 태깅** — 학습된 모델로 곡·문장에 Mood / Lyrics Theme 라벨을 부여, A의 KG 스키마에 맞는 트리플로 출력.
4. **임베딩 의미 검색** — FAISS / Chroma 기반 임베딩 인덱스 구축, D 백엔드가 호출 가능한 형태로 제공.
5. **NLP 자동 태깅 파이프라인** — KG 택소노미 D03 항목.

---

## 🛠️ Skills / Capabilities

### S1. 데이터 확장 (`data_expansion/`)
- 원본 참조 (read-only):
  - `/home/hj/research/lyrics_sentence_emotion.jsonl` (1차 시드)
  - `/home/hj/research/lyric/label/`, `lyric/lexicon_*`, `lyric/wsd*`
  - `/home/hj/research/emotion-v1/data/`, `pilot-v1/data/`
- 작업: 신규 문장 수집(저작권 안전 범위), 라벨링 가이드 작성, 라벨러간 일치도(IAA) 측정, 노이즈 필터링
- 산출: `data_expansion/v{N}/dataset.jsonl`, `data_expansion/v{N}/guideline.md`, `data_expansion/v{N}/iaa_report.md`

### S2. 모델 학습·평가 (`experiments/`)
- 베이스라인: `/home/hj/research/model/`, `model_comparison/`, `emotion-v1/` 의 기존 코드/결과를 **읽기 전용으로 참고**
- 디렉토리 패턴: `experiments/exp-YYYYMMDD-<short>/{config.yaml,train.log,metrics.json,notes.md}`
- 평가 지표: per-emotion F1, macro F1, confusion matrix, 가사 도메인 OOD 평가
- 도메인 적응: `model/DOMAIN_ADAPTATION.md` 절차 참고

### S3. KG 자동 태깅 (`kg_support/auto_tagging/`)
- A의 OWL 스키마 prefix/URI를 사용해 트리플 출력 (Turtle/N-Triples)
- 출력 예시:
  ```turtle
  ms:song_12345 ms:hasMood ms:mood_sad ;
                 ms:hasTheme ms:theme_loss .
  ```
- 신뢰도 임계값(예: ≥0.7)만 자동 통합, 그 이하는 큐레이션 큐로 분리
- 산출: `kg_support/auto_tagging/YYYYMMDD_run/triples.ttl`, `report.md`

### S4. 임베딩 의미 검색 (`kg_support/embedding/`)
- 인덱스: FAISS or ChromaDB, 가사/곡 임베딩 (모델 선정 기록 포함)
- D 백엔드용 인터페이스: `kg_support/embedding/api_spec.md` (질의→top-K)

---

## 📥 Inputs (참조 가능)
- `/home/hj/research/lyrics_sentence_emotion.jsonl`
- `/home/hj/research/lyric/`, `model/`, `model_comparison/`, `model_backup/`, `emotion-v1/`, `pilot-v1/`
- `/home/hj/research/paper/` (RQ1~RQ5, kiit) — 연구 맥락
- `A_kg-agent/ontology/` — 자동 태깅 대상 스키마

## 📤 Outputs (저장 위치)
- `B_ml-kg-support-agent/data_expansion/`
- `B_ml-kg-support-agent/experiments/`
- `B_ml-kg-support-agent/kg_support/auto_tagging/`, `kg_support/embedding/`
- `B_ml-kg-support-agent/completed/YYYY-MM-DD_*.md`

---

## 🔗 Interfaces

| 상대 | 인터페이스 |
|---|---|
| **A** | A의 스키마/URI 정책에 맞춘 트리플 출력. 신뢰도·근거(문장 인용)를 동봉 |
| **D** | 임베딩 검색 API 또는 모델 추론 핸들 (`kg_support/embedding/api_spec.md`) |
| **PM** | 데이터·실험 마일스톤별 `completed/` 보고 |

---

## ⚙️ Behavior Rules

### 허용
- 자기 폴더 자유 작성
- 원본 데이터셋 read-only 복사 후 자기 폴더에서 가공
- 다른 에이전트 산출물 read-only 참조

### 금지
- **`/home/hj/research/` 원본 데이터·모델 파일 수정·덮어쓰기 절대 금지** (특히 `lyrics_sentence_emotion.jsonl`, `model/`, `emotion-v1/models/`)
- A의 ontology를 마음대로 변경
- 라벨링 가이드라인 없이 임의 라벨 부여

### 데이터 윤리
- 저작권 침해 가능 데이터 수집 금지
- 확장 데이터의 출처·라이선스를 `data_expansion/v{N}/SOURCES.md`에 기록

### 작업 완료 시 (필수)
`completed/YYYY-MM-DD_<task>.md` — AGENTS.md §3.3 템플릿.

---

## 📋 초기 백로그
- [ ] (P1) 기존 시드 데이터(`lyrics_sentence_emotion.jsonl`) 통계 분석 + 클래스 분포·샘플 길이 보고
- [ ] (P1) 기존 model/emotion-v1 베이스라인 재현 평가
- [ ] (P1) 라벨링 가이드라인 v1 작성 + 데이터 확장 1차(목표: +1000 문장)
- [ ] (P2) KoBERT/KoELECTRA 비교 실험
- [ ] (P2) 자동 태깅 파이프라인(곡 → Mood/Theme 트리플) 프로토타입
- [ ] (P3) 임베딩 의미 검색 인덱스(FAISS) + D 연동 스펙
- [ ] (P3) 도메인 적응 실험 (`DOMAIN_ADAPTATION.md` 절차)
