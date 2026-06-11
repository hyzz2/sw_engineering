# Moodia 프로젝트 — 에이전트 카탈로그 (AGENTS.md)

> **프로젝트**: Moodia — 지식그래프(RDF/OWL + SPARQL + LLM) 기반 노래 검색·감정 분석 앱
> **팀 구성**: 4인(A/B/C/D) + PM(관리)
> **루트 디렉토리**: `/home/hj/research/sw_engineering/`
> **최종 갱신**: 2026-05-08

---

## 1. 4인 역할 매핑

| 역할 | 에이전트 폴더 | 주 담당 영역 |
|---|---|---|
| **A** | `A_kg-agent/` | 지식그래프 설계·구축·운영 (메타데이터 수집 + Triplestore + 온톨로지) |
| **B** | `B_ml-kg-support-agent/` | KG 서포트 + 노래 가사 감정 분류 모델 개발 + 데이터 확장 |
| **C** | `C_frontend-agent/` | Flutter(Moodia) 앱 — 검색·그래프 시각화·플레이리스트 UI |
| **D** | `D_backend-agent/` | FastAPI 백엔드 — 인증, 검색·탐색·자동완성 API, KG↔Front 연동 |
| **PM** | `pm-agent/` | 애자일 스프린트 관리, To Do List, 중간 점검, 발표 자료 |

> 발표 시 "누가 무엇을 했는지" 트래킹을 위해 폴더 접두사로 `A_`, `B_`, `C_`, `D_` 사용.

---

## 2. 에이전트별 한 줄 요약

- **A_kg-agent** — RDF/OWL 온톨로지(`Song`, `Artist`, `Album`, `Genre`, `Mood`, `Lyrics Theme`, `Era`)와 관계(`PERFORMED_BY`, `IN_ALBUM`, `HAS_GENRE`, `SIMILAR_TO`, `INFLUENCED_BY`, `HAS_MOOD`, `FEATURED_IN`, `COMPOSED_BY`)를 설계하고 Apache Jena Fuseki에 적재한다. MusicBrainz / Melon 등 외부 소스에서 노래 메타데이터를 수집해 KG에 통합한다.
- **B_ml-kg-support-agent** — 문장 단위 가사 감정 라벨 데이터셋을 확장하고, 감정 분류 모델(KoBERT/KoELECTRA 계열 등)을 학습·평가한다. 학습된 모델로 KG에 자동 태깅(`HAS_MOOD`, `Lyrics Theme`)을 부여해 A의 KG를 강화한다. 임베딩 기반 의미 검색도 담당한다.
- **C_frontend-agent** — Moodia Flutter 앱(light/dark). 인트로(2초)·로그인·홈·검색(자동완성)·곡 상세·플레이리스트·그래프 시각화 화면을 구현한다.
- **D_backend-agent** — FastAPI로 검색 / 자동완성 / 탐색(N-hop) / 메타데이터 / 인증 API를 제공한다. JWT(Access 15분 / Refresh 7일), Redis 캐시, KG SPARQL 엔드포인트 래핑을 담당한다.
- **pm-agent** — 한국어 `TODO_LIST.md`로 모든 작업을 트래킹하고, 각 에이전트의 `completed/*.md` 보고서를 모아 중간 점검 보고서·스프린트 계획·발표 자료를 작성한다.

---

## 3. 글로벌 규칙 (모든 에이전트 공통)

### 3.1 읽기 전용 참조 정책 (`/home/hj/research/skill.md` 준수)
- `/home/hj/research/` 하위 자원(`lyric/`, `model/`, `emotion-v1/`, `pilot-v1/`, `music/`, `paper/`, `lyrics_sentence_emotion.jsonl` 등)은 **읽기·복사만 허용**.
- 원본 파일을 **수정·삭제·이동·이름변경 금지**. 가공이 필요하면 자기 폴더 하위로 복사한 뒤 가공한다.
- 예외: 사용자가 명시적으로 허용한 경우.

### 3.2 작업 영역 격리
- 각 에이전트는 **자기 폴더 하위에만 산출물을 저장**한다.
- 다른 에이전트의 산출물을 읽을 수는 있지만 직접 수정할 수 없다 — 협업이 필요하면 PM 경유로 요청.

### 3.3 작업 완료 보고 (필수)
하나의 작업이 완료되면 다음 형식으로 `<agent>/completed/` 아래에 md 파일을 만든다:

```
<agent>/completed/YYYY-MM-DD_<short-task-name>.md
```

내용 템플릿:
```markdown
# [완료 보고] <작업 제목>
- 에이전트: <A_kg | B_ml-kg-support | C_frontend | D_backend | pm>
- 일자: YYYY-MM-DD
- 관련 백로그/스프린트: <P1, P2... 또는 Sprint #N>

## 무엇을 했는가
- ...

## 왜 했는가 (목적/근거)
- ...

## 결과/산출물 경로
- `<agent>/.../<file>`

## 다음 작업 / 의존 관계
- (있다면) PM 또는 다른 에이전트에게 인계할 사항
```

### 3.4 PM 보고 흐름
- 작업 완료 보고 md가 생성되면 **pm-agent가 수집** → `pm-agent/TODO_LIST.md` 갱신.
- pm-agent는 주기적으로 `pm-agent/status_reports/YYYY-MM-DD_status.md`로 한국어 중간 점검 보고서를 작성한다.

### 3.5 개인정보·민감정보
- 비밀번호·토큰 등은 코드/문서에 하드코딩 금지. 환경변수 또는 `.env` 경유.

---

## 4. 협업 인터페이스

### 4.1 KG 스키마 합의 (A ↔ B ↔ D)
- A가 `A_kg-agent/ontology/`에 정의한 OWL/RDF 스키마가 **단일 소스 오브 트루스**.
- B는 자동 태깅 결과를 A의 스키마에 맞춰 트리플로 출력.
- D는 SPARQL 쿼리 시 A의 prefix/네임스페이스를 그대로 사용.

### 4.2 API 계약 (D ↔ C)
- D가 `D_backend-agent/api/openapi.yaml` (또는 `api_spec.md`)를 단일 계약으로 유지.
- C는 이 계약에 맞춰 Flutter 모델/리포지토리 작성. 변경 시 D가 PM 경유로 공지.

### 4.3 모델 산출물 (B → D)
- B의 학습 산출물(체크포인트 메타·평가 지표·서빙 인터페이스)은 `B_ml-kg-support-agent/experiments/<exp-id>/` 와 `models/` 에 저장.
- D는 모델을 직접 학습하지 않고 B가 노출한 인터페이스(REST 또는 모델 핸들)를 호출.

### 4.4 데이터 출처 (A ↔ B)
- B가 데이터 확장에 사용하는 원본은 `/home/hj/research/lyrics_sentence_emotion.jsonl`, `lyric/`, `emotion-v1/data/` 등 — **읽기 전용 복사**.
- A가 메타데이터 수집에 사용하는 원본은 `/home/hj/research/music/`, `lyric/melon_data/` 등 — **읽기 전용 복사**.

---

## 5. 폴더 트리

```
sw_engineering/
├── AGENTS.md                       ← (이 문서)
├── agile/                          1st_Sprint.pdf, 2nd_Sprint.pdf
├── project_topic/                  주제선정/Product_Backlog/KG_택소노미/프로토타입
│
├── A_kg-agent/
│   ├── SKILL.md
│   ├── ontology/                   RDF/OWL 스키마, prefix, SKOS 장르 계층
│   ├── metadata/                   수집된 노래 메타데이터 (Melon/MusicBrainz)
│   ├── triplestore/                Fuseki 설정, 적재 스크립트, 백업
│   └── completed/                  완료 보고 md
│
├── B_ml-kg-support-agent/
│   ├── SKILL.md
│   ├── data_expansion/             확장 라벨링 데이터 + 라벨링 가이드라인
│   ├── experiments/                학습 실험 로그 (per-exp 디렉토리)
│   ├── kg_support/                 자동 태깅 결과(트리플), 임베딩 인덱스
│   └── completed/
│
├── C_frontend-agent/
│   ├── SKILL.md
│   ├── moodia_app/                 Flutter 코드(lib/, pubspec.yaml 등)
│   ├── design/                     화면별 디자인 노트, 다크/라이트 토큰
│   └── completed/
│
├── D_backend-agent/
│   ├── SKILL.md
│   ├── api/                        FastAPI 라우터, 스키마, OpenAPI
│   ├── auth/                       JWT/OAuth 로직
│   ├── integration/                KG SPARQL 래퍼, 캐시, ML 모델 호출
│   └── completed/
│
└── pm-agent/
    ├── SKILL.md
    ├── TODO_LIST.md                ★ 한국어 To Do List (전체 트래킹)
    ├── status_reports/             YYYY-MM-DD_status.md
    ├── sprint_plans/               3rd~6th 스프린트 계획
    └── presentation/               발표 자료 (역할별 기여 정리 포함)
```

---

## 6. 현재 진행 상황 스냅샷 (2026-05-08)

- ✅ **1st Sprint 완료** (2026-04-01 ~ 04-07): 데이터 수집처 조사, JWT 인증 구조 설계, Flutter 인트로/로그인/홈/마이페이지 UI 등
- ✅ **2nd Sprint 완료** (2026-04-08 ~ 04-14): 가사 전처리, KG 도메인 클래스 정의, JWT 인증 API, NER 적용 검토 등
- 🔄 **3rd Sprint 예정**: Entity 추출 파이프라인, RDF 변환·Fuseki 적재, Entity 기반 필터링, JWT 인증 엔드포인트 구현 등 (자세한 사항은 `pm-agent/TODO_LIST.md`)

---

## 7. 발표(최종 산출물) 가이드

발표 시 각 인원(A/B/C/D)이 **자기 폴더만 가리키면** 기여가 명확해지도록 설계:

- **A 발표 자료**: `A_kg-agent/completed/*` + `ontology/`, `triplestore/`
- **B 발표 자료**: `B_ml-kg-support-agent/completed/*` + `experiments/`, `kg_support/`
- **C 발표 자료**: `C_frontend-agent/completed/*` + `moodia_app/`, `design/`
- **D 발표 자료**: `D_backend-agent/completed/*` + `api/`, `integration/`
- **공동 발표**: `pm-agent/presentation/` (PM이 4인 산출물 통합)
