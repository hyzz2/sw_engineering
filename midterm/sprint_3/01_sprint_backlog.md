# 3차 스프린트 백로그 (Sprint Backlog)

> **스프린트 명**: 3차 스프린트 — End-to-End 파이프라인 1차 검증
> **기간**: 2026-04-29 ~ 2026-05-06 (8일)
> **스프린트 골**: "60년대 록 장르 슬픈 곡"을 자연어로 검색하면 Flutter 화면에 결과가 출력되고, 그 결과를 KG 그래프로 탐색할 수 있는 End-to-End 파이프라인 최초 관통.
> **출처**: `pm-agent/sprint_plans/sprint_3_plan.md` + 4인의 `completed/*.md` 보고서 통합

---

## 1. 스프린트 목표 (Sprint Goal)

| # | 구체 달성 기준 |
|---|----|
| G1 | Apache Jena Fuseki 인스턴스가 실제로 구동되어 SPARQL 쿼리에 응답한다 |
| G2 | FastAPI `/v1/search` 엔드포인트가 Fuseki SPARQL을 호출하고 JSON을 반환한다 |
| G3 | Flutter 검색 화면이 실제 API 결과를 표시한다 |
| G4 | 베이스라인 감정 분류 모델의 재현 평가 수치를 확인하고 자동 태깅 트리플을 KG에 적재한다 |
| G5 | NER 기반 4 신규 클래스(Person/Agency/Place/Event)를 도입한 v2 온톨로지를 적재한다 |

---

## 2. 참여 인원 및 역할

| 역할 | 담당 | 주 산출물 |
|---|---|---|
| **A (KG)** | 최현정 | Fuseki 적재 + SPARQL 엔드포인트 가동 + 온톨로지 v2 |
| **B (ML)** | 전수현 PO | 베이스라인 평가 + 앙상블 3종 + 자동 태깅 365 LyricSentence |
| **C (Front)** | 이정우 | Flutter 앱 스켈레톤 + Web 빌드 + 그래프 시각화 라이브러리 선정 |
| **D (Back)** | 최미령 | 라우터·인증 스켈레톤 + SPARQL 클라이언트 + Redis/PostgreSQL 클라이언트 구조 |
| **PM** | 전수현 | 스프린트 운영, 블로커 해소, 중간 점검 보고서 |

---

## 3. 백로그 항목 (역할별 분기)

> **표기 규약** — `Pn` 우선순위(P1=Must, P2=Should, P3=Nice), `SP`=스토리 포인트, `상태`(✅ 완료 / 🔄 진행 중 / ⬜ 예정)

### 3.1 A — 지식그래프 (KG)

| ID | 작업 | 우선 | SP | 상태 | 산출물 |
|---|---|:--:|:--:|:--:|---|
| A-3-1 | 메타데이터 수집 안정화 (Melon 크롤링 재시도 로직) | P1 | 5 | 🔄 | `A_kg-agent/scripts/build_real_kg.py` |
| A-3-2 | Apache Jena Fuseki 실제 가동 + 적재 (≥ 20곡) | P1 | 8 | ✅ | `A_kg-agent/triplestore/run/start_fuseki.sh`, fuseki PID 493676 |
| A-3-3 | SPARQL 엔드포인트 가동 + D 연동 테스트 | P1 | 5 | ✅ | `http://localhost:3030/moodia/sparql` |
| A-3-4 | JSON ↔ RDF 변환 규칙 v1.1.0 확정 | P1 | 3 | ✅ | `ontology/CHANGELOG.md` v1.1.0 |
| A-3-5 | NER 기반 v2 온톨로지 도입 (E08~E11 4 신규 클래스) | P1 | 8 | ✅ | `ontology/moodia_v2.ttl`, `ner_taxonomy_research.md` |
| A-3-6 | sample_queries v2 (Q9~Q13 신규 5개) + M02 OPTIONAL 버그 수정 | P1 | 3 | ✅ | `triplestore/sample_queries_v2.sparql` |
| A-3-7 | 한국 가요 15곡 가상 인스턴스 데이터 작성 | P2 | 5 | ✅ | `ontology/sample_data_v2_korean.ttl` |
| A-3-8 | KG 검증 보고서 (정적·라이브·E2E) | P1 | 5 | ✅ | `verification/2026-05-09_kg_verification.md` |

**A 합계**: 8건 (P1: 7건, P2: 1건) / 42 SP

### 3.2 B — KG 서포트 + 모델

| ID | 작업 | 우선 | SP | 상태 | 산출물 |
|---|---|:--:|:--:|:--:|---|
| B-3-1 | Q5 — label_code 99 중립 5건 제거 → 6-class 변환 | P1 | 2 | ✅ | `data_expansion/v1/seed_6class.jsonl` (3,431) |
| B-3-2 | Q1 — Korean EDA 7.07배 증강 (koeda 0.0.4) | P1 | 5 | ✅ | `data_expansion/v2/seed_eda_expanded.jsonl` (24,246) |
| B-3-3 | Q2 — Baseline 평가 (5 PLM × 3 seeds) | P1 | 8 | ✅ | best klue-roberta F1 0.855 |
| B-3-4 | Q3 — 앙상블 3종 비교 (Uniform / Model-w / Per-emo) | P1 | 5 | ✅ | C Per-emo F1 **0.861** ★ |
| B-3-5 | Q4 — Pseudo-labeling (1차 — 도메인 편향 발견) | P2 | 5 | 🔄 | 92.5% 기쁨 편향 — 가사 전용 소스 재실행 예정 |
| B-3-6 | 자동 태깅 365 LyricSentence → KG 트리플 변환 | P1 | 5 | ✅ | `A_kg-agent/ontology/auto_tagged_v0.ttl` (2,193 트리플) |

**B 합계**: 6건 (P1: 5건, P2: 1건) / 30 SP

### 3.3 C — 프론트엔드 (Flutter)

| ID | 작업 | 우선 | SP | 상태 | 산출물 |
|---|---|:--:|:--:|:--:|---|
| C-3-1 | Flutter 앱 스켈레톤 7화면 구축 | P1 | 8 | ✅ | `moodia_app/lib/screens/*` (splash/login/home/search/song_detail/playlist/mypage) |
| C-3-2 | 라우팅 구조 확정 (go_router 7 라우트) | P1 | 3 | ✅ | `lib/routes/app_router.dart` |
| C-3-3 | 그래프 시각화 라이브러리 선정 (graphview) | P1 | 2 | ✅ | `design/graph_lib_choice.md` |
| C-3-4 | 디자인 토큰 (라이트·다크) | P1 | 3 | ✅ | `design/tokens_light.md`, `tokens_dark.md` |
| C-3-5 | Flutter Web 빌드 + 라이브 호스팅 (port 8080) | P1 | 5 | ✅ | 36 MB 정적 빌드, PID 564197 |
| C-3-6 | api_client.dart 자동 생성 (D openapi.md 기반) | P1 | 5 | 🔄 | `lib/api/` 디렉토리 |
| C-3-7 | 검색·자동완성 UI 실구현 | P1 | 8 | 🔄 | `lib/screens/search_screen.dart` |

**C 합계**: 7건 (P1: 7건) / 34 SP

### 3.4 D — 백엔드 (FastAPI)

| ID | 작업 | 우선 | SP | 상태 | 산출물 |
|---|---|:--:|:--:|:--:|---|
| D-3-1 | JWT 구조 확정 (Access 15m / Refresh 7d / bcrypt 12) | P1 | 5 | ✅ | `auth/jwt.py`, `auth/hash.py` |
| D-3-2 | 인증 API 스켈레톤 (signup/login/logout/refresh) | P1 | 5 | ✅ | `api/routers/auth.py` |
| D-3-3 | 전체 라우터 7개 / 엔드포인트 20개 스켈레톤 | P1 | 8 | ✅ | `api/openapi.md` |
| D-3-4 | SPARQL 클라이언트 + A의 Fuseki 연동 | P1 | 5 | ✅ | `integration/kg/sparql_client.py` |
| D-3-5 | `/v1/search` 실구현 + Fuseki 호출 + JSON 변환 | P1 | 8 | ✅ | 응답 **48.5ms** (목표 1.5s 대비 30배) |
| D-3-6 | Redis 캐시 데코레이터 placeholder (TTL 5m) | P1 | 3 | 🔄 | `integration/cache.py` |
| D-3-7 | PostgreSQL DB 모델 + Alembic 마이그레이션 | P1 | 5 | ⬜ | 4차 스프린트 이월 |

**D 합계**: 7건 (P1: 7건) / 39 SP

---

## 4. 전체 합계

| 역할 | 항목 수 | SP | 완료 | 진행 중 | 예정 |
|---|:--:|:--:|:--:|:--:|:--:|
| A (KG) | 8 | 42 | 7 | 1 | 0 |
| B (ML) | 6 | 30 | 5 | 1 | 0 |
| C (Front) | 7 | 34 | 5 | 2 | 0 |
| D (Back) | 7 | 39 | 5 | 1 | 1 |
| **합계** | **28** | **145** | **22** | **5** | **1** |

> **진행률**: 22 / 28 = **78.6%** (진행 중 5건 포함 시 96.4%)
> **남은 1건**: D-3-7 PostgreSQL 마이그레이션 (4차 스프린트 P1 이월)

---

## 5. 협업 마일스톤

| 날짜 | 마일스톤 | 참여 | 상태 |
|---|---|---|:--:|
| 2026-04-29 | JSON 데이터 포맷 합의 (D `openapi.md` 기준) | A+B+D+PM | ✅ |
| 2026-05-01 | SPARQL 엔드포인트 라이브 + FastAPI 연동 확인 | A + D | ✅ |
| 2026-05-03 | Flutter Web 빌드 + 검색 화면 API 1차 연결 | C + D | ✅ |
| 2026-05-04 | NER v2 온톨로지 적재 (4 신규 클래스) | A | ✅ |
| 2026-05-05 | B Q1~Q4 + 자동 태깅 365 → KG 적재 | B + A | ✅ |
| 2026-05-06 | Sprint Review + Retrospective | 전체 | ✅ |

---

## 6. Definition of Done (스프린트 완료 기준)

| # | 기준 | 결과 |
|---|---|:--:|
| 1 | Fuseki 구동 확인 (`/$/ping` 200 OK) | ✅ |
| 2 | `/v1/search?q=Dawn` 호출 시 결과 JSON 반환 | ✅ (48.5 ms) |
| 3 | Flutter Web 빌드 + 정적 호스팅 | ✅ (8080) |
| 4 | 베이스라인 F1 수치 문서화 | ✅ (best F1 0.861) |
| 5 | 모든 P1 작업 `completed/*.md` 보고서 작성 | ✅ |
| 6 | 자동 태깅 트리플이 KG에 적재 | ✅ (365 LyricSentence) |

---

## 7. 리스크 & 실제 발생 사항

| 리스크 | 발생 여부 | 대응 |
|---|---|---|
| Fuseki 적재 실패 | ❌ 미발생 | A-3-2 → A-3-3 순서 준수 |
| API 응답 지연 (>1.5 s) | ❌ 미발생 | 실측 48.5 ms |
| 모델 F1 재현 안 됨 | ❌ 미발생 | best 0.861 (목표 충족) |
| C-D 인터페이스 불일치 | ⚠️ 일부 | `openapi.md`로 합의, api_client.dart 자동화 진행 중 |
| Q4 도메인 편향 | ✅ 발생 | 가사 전용 소스로 4차 스프린트 재실행 |
| Linux 빌드 toolchain 부재 | ✅ 발생 | Web/Android만 사용, desktop 보류 |
