# Moodia 4인 기여 매트릭스

> **기준일**: 2026-05-08
> **작성**: pm-agent
> **범례**: ✅ 완료 (보고서 경로) / 🔄 진행 중 / ⬜ 예정

---

## 기능별 기여 매트릭스

| 기능 / 백로그 ID | 우선 | A (KG) | B (ML·데이터) | C (Flutter) | D (FastAPI) |
|---|---|---|---|---|---|
| **온톨로지 설계 (7클래스·8관계)** | P1 | ✅ `A_kg-agent/completed/2026-05-08_ontology_v1.md` | ⬜ | ⬜ | ⬜ |
| **URI·Prefix 정책 확정** | P1 | ✅ `A_kg-agent/ontology/prefixes.md` | ⬜ | ⬜ | ⬜ |
| **SPARQL 샘플 쿼리 8종** | P1 | ✅ `A_kg-agent/triplestore/sample_queries.sparql` | ⬜ | ⬜ | ⬜ |
| **SPARQL 엔드포인트 명세** | P1 | ✅ `A_kg-agent/triplestore/endpoint_spec.md` | ⬜ | ⬜ | ✅ (클라이언트 구현) |
| **Apache Jena Fuseki 설정** | P1 | ✅ `A_kg-agent/triplestore/fuseki-config.ttl` (스켈레톤) | ⬜ | ⬜ | ⬜ |
| **Fuseki 실적재 + 엔드포인트 가동** | P1 | 🔄 | ⬜ | ⬜ | 🔄 (연동 테스트) |
| **MusicBrainz ETL 파이프라인** | P2 | ⬜ | ⬜ | ⬜ | ⬜ |
| **시드 데이터 통계 분석 (3,436문장)** | P1 | ⬜ | ✅ `B_ml-kg-support-agent/completed/2026-05-08_seed_data_analysis.md` | ⬜ | ⬜ |
| **라벨링 가이드라인 v1** | P1 | ⬜ | ✅ `B_ml-kg-support-agent/data_expansion/v1/guideline.md` | ⬜ | ⬜ |
| **데이터 확장 출처 후보 조사** | P1 | ⬜ | ✅ `B_ml-kg-support-agent/data_expansion/v1/SOURCES.md` | ⬜ | ⬜ |
| **Mood 라벨 ↔ KG hasMood 매핑** | P1 | 🔄 (스키마 합의) | 🔄 (스키마 합의) | ⬜ | ⬜ |
| **베이스라인 모델 재현 평가** | P1 | ⬜ | ⬜ | ⬜ | ⬜ |
| **자동 태깅 프로토타입** | P1 | ⬜ | ⬜ | ⬜ | ⬜ |
| **데이터 확장 +1000문장** | P2 | ⬜ | ⬜ | ⬜ | ⬜ |
| **Flutter 앱 스켈레톤 (7화면)** | P1 | ⬜ | ⬜ | ✅ `C_frontend-agent/completed/2026-05-08_app_skeleton.md` | ⬜ |
| **라우팅 구조 확정 (7 라우트)** | P1 | ⬜ | ⬜ | ✅ `C_frontend-agent/moodia_app/lib/routes/app_router.dart` | ⬜ |
| **그래프 시각화 라이브러리 선정** | P1 | ⬜ | ⬜ | ✅ `C_frontend-agent/design/graph_lib_choice.md` | ⬜ |
| **디자인 토큰 (라이트·다크)** | P1 | ⬜ | ⬜ | ✅ `C_frontend-agent/design/tokens_light.md`, `tokens_dark.md` | ⬜ |
| **검색·자동완성 UI 실구현** | P1 | ⬜ | ⬜ | ⬜ | ⬜ |
| **그래프 시각화 POC** | P2 | ⬜ | ⬜ | ⬜ | ⬜ |
| **플레이리스트 CRUD UI** | P2 | ⬜ | ⬜ | ⬜ | ⬜ |
| **JWT 인증 구조 확정 (15m/7d)** | P1 | ⬜ | ⬜ | ⬜ | ✅ `D_backend-agent/completed/2026-05-08_backend_skeleton.md` |
| **인증 API 스켈레톤 (signup/login/logout/refresh)** | P1 | ⬜ | ⬜ | ⬜ | ✅ `D_backend-agent/api/routers/auth.py` |
| **전체 API 스켈레톤 (7 라우터, 19 엔드포인트)** | P1 | ⬜ | ⬜ | ⬜ | ✅ `D_backend-agent/api/openapi.md` |
| **SPARQL 클라이언트 연동 구조** | P1 | ⬜ | ⬜ | ⬜ | ✅ `D_backend-agent/integration/kg/sparql_client.py` |
| **즐겨찾기·사용자-곡 관계 스키마** | P1 | ⬜ | ⬜ | ⬜ | ✅ `D_backend-agent/api/schemas/song.py` |
| **API 응답 JSON 구조 합의** | P1 | ⬜ | ⬜ | 🔄 | 🔄 |
| **Redis 캐시 실연결 (TTL 5분)** | P1 | ⬜ | ⬜ | ⬜ | ⬜ |
| **PostgreSQL DB 모델·마이그레이션** | P1 | ⬜ | ⬜ | ⬜ | ⬜ |
| **사용자 인증 UI + D 연동** | P2 | ⬜ | ⬜ | ✅ (1·2차 스프린트) | ✅ (1·2차 스프린트) |

---

## 진행률 요약

| 에이전트 | 완료 항목 수 | 진행 중 | 예정 |
|---|---|---|---|
| A (KG) | 5 | 2 | 3 |
| B (ML) | 3 | 1 | 3 |
| C (Flutter) | 5 | 1 | 3 |
| D (FastAPI) | 5 | 1 | 3 |

---

## 역할별 요약

**A (KG / 최현정)** — Moodia의 지식 뼈대를 완성했다. OWL 2 온톨로지(7클래스·8관계), URI 정책, SPARQL 샘플 쿼리 8종, Fuseki 설정 스켈레톤을 3차 스프린트 첫날에 납품해 B·D 에이전트가 즉시 작업에 착수할 수 있는 기반을 마련했다.

**B (ML / 전수현)** — 감정 분류 모델의 데이터 토대를 닦았다. 시드 3,436문장의 통계 분석, 라벨 불균형 발견(220:1) 및 해소 전략 설계, 라벨링 가이드라인 v1 작성, AI Hub 등 확장 출처 조사를 완료해 모델 학습 전 데이터 품질을 확보했다.

**C (Flutter / 이정우)** — Moodia 앱의 화면 구조를 완성했다. Riverpod·go_router·graphview 기반 Flutter 스켈레톤(7화면·7라우트), 라이트/다크 디자인 토큰, API 클라이언트 기반 코드를 구축해 이후 실제 화면 구현이 일관성 있게 진행될 기반을 마련했다.

**D (FastAPI / 최미령)** — 백엔드 API의 전체 골격을 완성했다. 7개 라우터·19개 엔드포인트 스켈레톤, JWT(15분/7일)·bcrypt cost 12 인증 구조, SPARQL 클라이언트 연동 구조, C와의 단일 API 계약(`openapi.md`)을 완료해 프론트엔드 연동의 기준점을 제공했다.
