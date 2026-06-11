# Moodia 프로젝트 To Do List

> **갱신일**: 2026-05-08
> **관리**: pm-agent
> **표기**: `[A]` `[B]` `[C]` `[D]` `[PM]` 는 담당 에이전트, `[전체]` 는 공동 작업
> **우선순위**: P1(Must) > P2(Should) > P3(Nice). SP는 스토리 포인트.

---

## 📊 한눈에 보기

| 구분 | 1차 스프린트 | 2차 스프린트 | 3차 스프린트 (예정) | 누적 |
|---|---|---|---|---|
| 완료 | 14 | 8 | 10 | 32 |
| 진행 중 | — | — | 2 | 2 |
| 할 일 | — | — | 7 | 7+ |
| 블로커 | 0 | 0 | 0 | 0 |

---

## ✅ 완료 (1차 스프린트, 2026-04-01 ~ 04-07)

> 출처: `agile/1st_Sprint.pdf` (Sprint Planning · Sprint Review · Retrospective)

### 공통
- [x] [전체] 요구사항 명세서 정리
- [x] [전체] 스크럼 역할 분담 (PO/SM: 전수현, KG: 최현정→A, 백엔드: 최미령→D, 프론트: 이정우→C)
- [x] [전체] Product Backlog 1차 작성
- [x] [전체] Sprint Planning + 7회 스크럼 회의 진행

### A (지식그래프)
- [x] [A] 데이터 수집처 조사 (Melon 수집 데이터 항목, 추가 수집 데이터 조사)
- [x] [A] API 수집 비교 (Melon API)
- [x] [A] MusicBrainz 데이터 수집 후보 조사

### D (백엔드)
- [x] [D] JWT 인증 API 구조 설계
- [x] [D] 기술 스택 사전 학습 (FastAPI/PostgreSQL)
- [x] [D] 개발 환경 구축 + PostgreSQL 접속 확인 / DB 생성
- [x] [D] FastAPI-PostgreSQL 연결 확인

### C (프론트엔드)
- [x] [C] 인트로(Splash) 2초 대기 화면 구축
- [x] [C] 메인 홈 화면 가로 스크롤 + 더미 데이터 UI 구축
- [x] [C] 마이페이지(프로필) 및 정보 수정 UI 구축
- [x] [C] 화면 간 이동(Navigation) 라우팅 흐름 연결

> Sprint Retrospective(1차): MT 일정 중에도 스크럼 진행 ✅ Keep / 처음 쓰는 기술·데이터 수집 시간 소요 ⚠️ Problem / 다음 스프린트는 Jira 도입 시도 🔬 Try

---

## ✅ 완료 (2차 스프린트, 2026-04-08 ~ 04-14)

> 출처: `agile/2nd_Sprint.pdf`

### B (KG 서포트 + 모델, 1·2차 시점에서는 전수현 PO가 가사 전처리 담당)
- [x] [B] (P1) 가사 데이터 통계 분석 (문장 수·토큰 수·반복 비율) — 5 SP
- [x] [B] (P1) 가사 반복 구간·후렴 구조·구어체 표현 식별 — 5 SP
- [x] [B] (P1) 형태소 분석기 후보 비교 + 가사 도메인 적합 분석기 선택 — 5 SP
- [x] [B] (P1) 문장·토큰 단위 가사 전처리 — 8 SP

### A (지식그래프)
- [x] [A] (P2) 가사 도메인 클래스 계층 정의 (Song/Lyrics/Sentence/Token) — 8 SP
- [x] [A] (P2) 가사 도메인 클래스 간 관계 정의 — 5 SP
- [x] [A] (P2) 곡·아티스트·앨범 메타데이터 외부 소스 수집 — 5 SP

### D + C (인증)
- [x] [D + C] (P2) 사용자 계정 생성 + 로그인/로그아웃 기능 — 3 SP

> Sprint Retrospective(2차): 역할 분담 + 공동 학습 ✅ Keep / NER 요구사항 누락으로 우선순위 재조정 ⚠️ Problem / 요구사항 변동 가능성 사전 점검 🔬 Try

---

## ✅ 완료 (3차 스프린트 — 2026-05-08 산출물)

> 출처: 각 에이전트 `completed/2026-05-08_*.md` 보고서

### A (지식그래프)
- [x] [A] (P1) Entity 포함 온톨로지 구조 최종 확정 — (2026-05-08, `A_kg-agent/ontology/moodia_v1.ttl`, 7클래스 8관계)
- [x] [A] (P1) URI 및 prefix 설계 정리·문서화 — (2026-05-08, `A_kg-agent/ontology/prefixes.md`)
- [x] [A] (P1) JSON ↔ RDF 매핑 규칙 확정 — 일부 완료 (v1.1.0 확정은 후속, `ontology/CHANGELOG.md` 등록)
- [x] [A] (P1) Apache Jena Fuseki 세팅 — 일부 완료 (설정 파일 `triplestore/fuseki-config.ttl` 작성, 실제 구동은 후속)
- [x] [A] (P1) SPARQL 샘플 쿼리 8종 작성 — (2026-05-08, `triplestore/sample_queries.sparql`)
- [x] [A] (P1) SPARQL 엔드포인트 명세 문서화 — (2026-05-08, `triplestore/endpoint_spec.md`)

### B (KG 서포트 + 모델)
- [x] [B] (P1) 시드 데이터(`lyrics_sentence_emotion.jsonl`) 통계·분포 보고 — (2026-05-08, 3,436문장·7라벨, `data_expansion/v1/statistics_report.md`)
- [x] [B] (P1) 라벨링 가이드라인 v1 작성 — (2026-05-08, `data_expansion/v1/guideline.md`)
- [x] [B] (P1) 데이터 확장 출처 후보 조사 — (2026-05-08, `data_expansion/v1/SOURCES.md`)

### C (프론트엔드)
- [x] [C] (1차 후속) 폰트 크기·그라데이션 색상 미세 조정 — 완료 (테마 토큰화, `design/tokens_light.md`, `tokens_dark.md`)
- [x] [C] (P1) Flutter 앱 스켈레톤 구축 — (2026-05-08, 7화면 placeholder, Riverpod/go_router/graphview)
- [x] [C] (P1) 라우팅 구조 확정 — (`lib/routes/app_router.dart`, 7개 라우트)
- [x] [C] (P1) 그래프 시각화 라이브러리 선정 — graphview 채택 (`design/graph_lib_choice.md`)

### D (백엔드)
- [x] [D] (P1) JWT 인증 구조 최종 확정 — (2026-05-08, Access 15m / Refresh 7d, bcrypt cost 12)
- [x] [D] (P1) 인증 API 엔드포인트 설계·구현 — 스켈레톤 완료 (`api/routers/auth.py`, signup/login/logout/refresh)
- [x] [D] (P1) 사용자–곡 관계(즐겨찾기 등) 데이터 구조 정의 — (`api/schemas/song.py`, favorites 라우터)
- [x] [D] (P1) 전체 API 스켈레톤(7개 라우터, 19개 엔드포인트) 구축 — (`api/openapi.md`)
- [x] [D] (P1) SPARQL 클라이언트 연동 구조 — (`integration/kg/sparql_client.py`)

---

## 🔄 진행 중 (3차 스프린트 — 합의 필요)

### C ↔ D 협업
- [ ] [C+D] (P1) API 응답 구조(JSON) 최종 확정 — D `openapi.md` 기반 C와 합의 진행 중
- [ ] [A+B] (P1) Mood 라벨 ↔ KG `ms:hasMood` 택소노미 매핑 합의 — A·B 간 스키마 협의 필요

---

## 📋 할 일 (3차 스프린트 계속 / 4차 스프린트 예정)

### A (지식그래프)
- [ ] [A] (P1) 메타데이터 수집 안정화 + Fuseki 실제 적재 + SPARQL 엔드포인트 가동
- [ ] [A] (P1) JSON ↔ RDF 변환 규칙 v1.1.0 완전 확정
- [ ] [A] (P2) MusicBrainz ETL 파이프라인 — 8 SP

### B (KG 서포트 + 모델)
- [ ] [B] (P1) 베이스라인 모델 재현 평가 (`model/`, `emotion-v1/`)
- [ ] [B] (P1) 자동 태깅 파이프라인 프로토타입 (HAS_MOOD, Lyrics Theme)
- [ ] [B] (P2) 데이터 확장 1차 +1000 문장 (AI Hub 라벨 매핑 후 통합)

### C (프론트엔드)
- [ ] [C] (P1) 검색·자동완성 UI 실제 구현 + `api_client.dart` D openapi.md 기반 자동 생성
- [ ] [C] (P2) 그래프 시각화 POC (graphview, song_detail 화면)
- [ ] [C] (P2) 하단 보관함(Like) 탭 화면 + 플레이리스트 CRUD UI

### D (백엔드)
- [ ] [D] (P1) 라우터 placeholder 실구현 (/auth, /search, /autocomplete)
- [ ] [D] (P1) Redis 캐시 실제 연결 (TTL 5분)
- [ ] [D] (P1) PostgreSQL DB 모델·마이그레이션 (Alembic)

### 전체 (4인 협업)
- [ ] [전체] JSON 데이터 포맷 최종 확정·공유
- [ ] [전체] RDF 변환 → Graph DB 적재까지 테스트
- [ ] [전체] End-to-End 파이프라인 1차 검증
- [ ] [전체] 역할별 산출물 통합 점검

### PM
- [x] [PM] 3차 스프린트 계획서 작성 → `pm-agent/sprint_plans/sprint_3_plan.md` — (2026-05-08)
- [x] [PM] 4인 기여 매트릭스 작성 → `pm-agent/presentation/role_contributions.md` — (2026-05-08)
- [x] [PM] 데모 시나리오 초안 → `pm-agent/presentation/demo_script.md` — (2026-05-08)
- [x] [PM] 중간 점검 보고서 작성 → `pm-agent/status_reports/2026-05-08_status.md` — (2026-05-08)
- [ ] [PM] 다음 중간 점검 보고서 작성 (3차 스프린트 종료일 2026-04-21) → `pm-agent/status_reports/`

---

## 🚧 블로커 / 리스크

(현재 없음 — 발견 시 이 섹션에 `에이전트 + 영향 + 예상 해소 일정`을 기록)

리스크 후보:
- 데이터 확장 시 저작권 이슈 (B): 출처/라이선스 명시 필수
- KG 스키마 잦은 변경: A·B·D 간 합의 후 변경, PM이 공지 중계
- 검색 성능 1.5s/95pct 목표 미달 가능: D Redis 캐시 + A SPARQL 인덱싱 필요

---

## 📈 12주 로드맵 (KG 택소노미 §4 기준)

| 단계 | 주차 | 핵심 산출물 | 본 프로젝트 매핑 |
|---|---|---|---|
| 1단계 MVP | 1~4주 | SPARQL 엔드포인트 + 자연어 검색 MVP | 1·2차 스프린트(완료) + 3차 스프린트 |
| 2단계 그래프 확장 | 5~8주 | 자동 태깅된 분위기/주제 KG + 인터랙티브 탐색기 | 4·5차 스프린트 |
| 3단계 지능형 기능 | 9~12주 | 추천 엔진 + 최종 발표 | 6차 스프린트 + 발표 |

---

## ⏰ 다음 점검 일정
- 매 스프린트 종료일에 PM이 `status_reports/YYYY-MM-DD_status.md` 발행
- 사용자가 "중간 보고해"라고 요청하면 즉시 본 TODO_LIST + 최근 status_report 요약 제공
