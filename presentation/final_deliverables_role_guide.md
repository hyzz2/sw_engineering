# 최종 발표 산출물 — 역할 분배 & LLM 프롬프트/자료 가이드

> 작성: pm-agent · 목적: 8개 발표 산출물(WBS / PERT·CPM / 임계경로 / 간트 / 부가산출물 / 아키텍처 / KG 쿼리결과 / GoF 패턴)을
> A~D 4인이 누가 무엇을 하고, LLM에 질의할 때 어떤 프롬프트와 어떤 자료를 붙여야 하는지 정리한다.
> 실명: **A=전수현(KG)** · **B=최현정(ML·데이터)** · **C=이정우(Flutter)** · **D=최미령(FastAPI)** · PM 통합=전수현(A 겸임).

---

## 0. 한눈에 보는 담당 매핑

| # | 산출물 | 주담당(Owner) | 입력 제공(Contributor) | 통합/검수 |
|---|---|---|---|---|
| 1 | WBS 차트 | **PM** | A·B·C·D 각자 자기 도메인 작업 분해 | PM |
| 2 | PERT/CPM | **PM** | 의존관계(A→B→D, D↔C 등)는 4인 합의 | PM |
| 3 | 임계경로 ES/EF/LS/LF | **PM** | (2번에서 자동 도출) | PM |
| 4 | 간트 차트(이름 표기) | **PM** | A·B·C·D 각자 시작·종료일+담당자명 | PM |
| 5 | 코드 외 부가 산출물 | **PM + 전원** | 비용산정=PM, 애자일=PM, 테스트=D, 데이터셋=B, 디자인=C, 온톨로지문서=A | PM |
| 6 | 아키텍처 | **D** | A(KG계층)·B(ML서빙)·C(앱계층) | D→PM |
| 7 | 지식그래프 쿼리 결과 | **A** | B(자동태깅 트리플)·D(API 래핑/렌더) | A→PM |
| 8 | GoF 디자인 패턴 | **전원 자기코드** | D·C 다수, A·B 보조 | PM 취합 |

> **중요**: 1·2·3번은 `pm-agent/presentation/wbs_cpm_schedule.md`에 **이미 초안 존재**(14주, 임계경로 A→D→F→I→K→M→N / A→D→G→I→K→M→N).
> → 남은 일은 (a) 각 멤버 실제 작업으로 **검증·보강**, (b) **차트로 시각화**, (c) **4번 간트(이름 포함)는 신규 작성**.

---

## 그룹 1: 프로젝트 일정 산출물 (1~4번, PM 주도)

이 4개는 한 묶음이다. **WBS → 의존관계 → CPM 계산 → 간트**로 이어지므로, 같은 작업표를 공유한다.
각 멤버는 "자기 도메인 작업 목록 + 소요기간 + 선행작업 + 담당자명"만 1행씩 PM에게 제출하면 된다.

### 멤버별 입력 양식 (A·B·C·D 공통 제출 양식)

| 작업ID | 작업명 | 담당자 | 소요(일/주) | 선행작업 | 산출물 경로 | 상태 |
|---|---|---|---|---|---|---|
| 예) D-3 | JWT 인증 API 구현 | 최미령 | 4일 | D-1(DB설계) | `D_backend-agent/api/routers/auth.py` | 완료 |

- **A(전수현)**: 온톨로지 설계 → URI정책 → SPARQL쿼리 → Fuseki적재 → 엔드포인트 (`A_kg-agent/completed/*`, `ontology/`, `triplestore/`)
- **B(최현정)**: 시드분석 → 라벨가이드 → 데이터증강 → 모델학습/평가 → 자동태깅 (`B_ml-kg-support-agent/completed/*`, `experiments/`)
- **C(이정우)**: 스플래시/홈 → 라우팅 → 디자인토큰 → 검색UI → 그래프시각화 (`C_frontend-agent/completed/*`, `moodia_app/lib/`)
- **D(최미령)**: 환경구축 → 인증 → API스켈레톤 → 검색/탐색 → 캐시/DB (`D_backend-agent/completed/*`, `api/`, `integration/`)

### 산출물 1 — WBS 차트

- **PM 할 일**: 4인 입력을 1.0~8.0 서비스 카테고리(이미 정의됨)에 매핑 → 트리 다이어그램으로 시각화.
- **LLM 프롬프트**:
  ```
  너는 SW공학 PM이다. 아래 4명(A 전수현/KG, B 최현정/ML, C 이정우/Flutter, D 최미령/FastAPI)의
  작업 목록을 입력으로 받아, Moodia 음악검색 앱의 WBS(Work Breakdown Structure)를 3레벨로 작성하라.
  - Level 1: 프로젝트, Level 2: 8개 서비스 카테고리(첨부), Level 3: 개별 작업(담당자 표기).
  - 출력: ① WBS 코드 체계(1.1, 1.2 ...) 표, ② mermaid graph TD 트리 다이어그램.
  - 작업이 8개 카테고리 중 어디에도 안 맞으면 별도로 표시하고 이유를 적어라.
  [첨부: 8개 서비스 카테고리 표 + 4인 작업 목록표]
  ```
- **제시 자료**: `wbs_cpm_schedule.md` §1.2(8 카테고리)·§1.3(상세 WBS 31행), 4인 입력 양식표.

### 산출물 2 — PERT/CPM 네트워크

- **PM 할 일**: WBS 작업을 활동(A~N)으로 묶고 **선행관계** 확정. 핵심은 "의존 선행작업 먼저 끝내고 지연 안 되게".
  - 데이터/KG 기반(D활동) → 검색(E)·KG탐색(F)·감정분석(G) → 자연어검색(I) → E2E(K) → 성능검증(M).
- **LLM 프롬프트**:
  ```
  아래 WBS 작업표(선행작업·소요기간 포함)로 PERT/CPM 활동 네트워크를 구성하라.
  - 각 활동에 노드ID(A,B,C...) 부여, 선행관계를 명시.
  - 출력: ① 활동목록표(활동/설명/선행/기간), ② mermaid flowchart LR 네트워크 다이어그램.
  - 병렬 가능 작업과 직렬(의존) 작업을 구분해서 설명하라. 단위는 '주'.
  [첨부: WBS 표 + 의존관계 메모]
  ```
- **제시 자료**: `wbs_cpm_schedule.md` §2(활동 A~N 14개, mermaid 네트워크).

### 산출물 3 — 임계경로 ES/EF/LS/LF

- **PM 할 일**: 2번 네트워크로 Forward/Backward Pass 계산, Slack=0인 임계경로 도출.
- **LLM 프롬프트**:
  ```
  아래 CPM 활동망에 대해 임계경로법을 계산하라.
  - Forward Pass: ES=max(선행 EF), EF=ES+기간 → 전체 최소완료기간.
  - Backward Pass: LF=min(후속 LS), LS=LF-기간.
  - Slack=LS-ES. Slack=0 활동 = 임계작업, 그 경로 = 임계경로.
  - 출력: ① 활동별 ES/EF/LS/LF/ST 표, ② 임계경로(들)와 총기간, ③ 비임계 작업의 여유시간 해석.
  계산은 단계별로 검산하라.
  [첨부: 2번 활동목록표(선행·기간)]
  ```
- **제시 자료**: `wbs_cpm_schedule.md` §3(ES/EF/LS/LF 표, 임계경로 A→D→F→I→K→M→N / A→D→G→I→K→M→N, 14주).
- **검수 포인트**: LLM이 계산을 틀리는 경우가 잦음 → PM이 표를 직접 재검산(특히 Backward Pass min 선택).

### 산출물 4 — 간트 차트 (역할별 이름 표기) ★신규

- **PM 할 일**: CPM의 ES/LF를 달력 일정으로 변환, **막대마다 담당자 실명** 표기. 임계작업은 색 강조.
- **각 멤버**: 자기 작업의 실제 시작일/종료일 + 본인 이름 제출(스프린트 1~4 기간: 04-01~05-20 기준).
- **LLM 프롬프트**:
  ```
  아래 작업표(작업/담당자/시작일/종료일/선행)로 간트 차트를 mermaid gantt 문법으로 작성하라.
  - section을 담당자(전수현/최현정/이정우/최미령)별로 나눠라.
  - 각 task 라벨에 담당자명을 포함하고, 임계경로 작업은 'crit' 태그로 표시.
  - 마일스톤(스프린트 종료일)을 milestone으로 추가하라.
  날짜는 2026-04-01 시작 기준.
  [첨부: 작업표 + 3번 임계경로 결과]
  ```
- **제시 자료**: 3번 ES/EF 결과, 스프린트 일정(`agile/1st,2nd_Sprint.pdf`, `pm-agent/sprint_plans/`), 4인 시작·종료일.

---

## 그룹 2: 기술 산출물 (5~8번)

### 산출물 5 — 코드 외 부가 산출물

"코드 말고 발표에 넣을 모든 것" → 항목별로 자연 담당이 다르다.

| 부가 산출물 | 담당 | 근거 자료 | LLM 활용 |
|---|---|---|---|
| 소프트웨어 비용 산정(LOC/FP/COCOMO) | **PM** | `소프트웨어 비용 산정 기법.pdf`, `3장_비용산정_보고서.md`, 13,440 LOC | 아래 프롬프트 |
| 애자일 운영(스프린트·회고·번다운) | **PM** | `agile/*.pdf`, `TODO_LIST.md`, `sprint_plans/` | 회고 요약 |
| 요구사항/백로그(P1/P2/P3·SP) | **PM** | `project_topic/KG_택소노미.pdf`, `Product_Backlog.pdf` | 추적표 생성 |
| 테스트 계획·결과 | **D** | API 라이브 검증 8건, 107ms 측정 | 테스트케이스 표 |
| 데이터셋 통계·라이선스 | **B** | `data_expansion/v1/statistics_report.md`, `SOURCES.md` | 분포 차트 |
| 디자인 시스템(라이트/다크 토큰) | **C** | `design/tokens_*.md` | 토큰표 정리 |
| 온톨로지 명세서·SKOS 계층 | **A** | `ontology/prefixes.md`, `moodia_v2.ttl` | 클래스/관계 문서화 |

- **비용산정 프롬프트(PM)**:
  ```
  Moodia 프로젝트 총 13,440 LOC(C 5,956 / D 3,861 / A 2,173 / B 1,450)를 기준으로
  COCOMO(기본형, organic 모드)로 노력(PM)·개발기간·인력을 추정하라.
  - 공식과 계수를 명시하고, FP 기반 추정과 비교하라.
  - 실제 4인×약 8주와 비교해 추정의 타당성을 논하라.
  [첨부: 3장_비용산정_보고서.md, LOC 분포]
  ```

### 산출물 6 — 아키텍처

- **주담당 D(최미령)**: 전체 시스템 아키텍처(Flutter→FastAPI→Fuseki/PostgreSQL/Redis/ML) 통합 다이어그램.
- **협업**: A=KG 계층(Fuseki·SPARQL), B=ML 서빙 인터페이스, C=앱 계층 화면 흐름.
- **LLM 프롬프트(D)**:
  ```
  아래 구성요소로 Moodia의 시스템 아키텍처 다이어그램을 mermaid로 그려라.
  - 계층: ① 클라이언트(Flutter, C) ② API 게이트웨이(FastAPI+JWT, D) ③ 데이터(Apache Jena Fuseki/SPARQL-A, PostgreSQL-D, Redis캐시-D) ④ ML(감정분류/임베딩, B).
  - 요청 흐름(검색→SPARQL→Fuseki, 자동태깅→KG)을 화살표로 표시하고, 각 노드에 담당자(A~D)를 라벨링.
  - 성능 목표(검색 107ms 실측/1.5s 목표, 자동완성 300ms)를 주석으로.
  - C4 모델의 Container 다이어그램 수준으로.
  [첨부: CLAUDE.md §8 아키텍처 ASCII, openapi.md, sparql_client.py]
  ```
- **제시 자료**: `CLAUDE.md §8`(아키텍처 블록), `D_backend-agent/api/openapi.md`, `integration/kg/sparql_client.py`, `A_kg-agent/triplestore/endpoint_spec.md`.

### 산출물 7 — 지식그래프 쿼리 결과

- **주담당 A(전수현)**: 대표 SPARQL 쿼리 + 실제 실행 결과(표/스크린샷). 라이브 트리플 128,836건 강조.
- **협업**: B=자동태깅 트리플(HAS_MOOD, Lyrics Theme) 결과, D=API로 래핑한 JSON 응답 형태.
- **LLM 프롬프트(A)**:
  ```
  아래 Moodia 온톨로지(7클래스·8관계, prefix ms:)에 대해 발표용 대표 SPARQL 쿼리 5종을 작성하고,
  각 쿼리가 어떤 사용자 질문("슬픈 60년대 록")에 답하는지, 예상 결과 스키마(컬럼)를 설명하라.
  - 1-hop, 3-hop, 감정필터(ms:hasMood), 유사곡(ms:SIMILAR_TO), 집계(COUNT) 각 1종 포함.
  - 출력: 쿼리 + 결과 표 예시 + 발표 멘트 1줄.
  [첨부: ontology/moodia_v2.ttl, prefixes.md, sample_queries_v2.sparql]
  ```
- **제시 자료**: `A_kg-agent/ontology/moodia_v2.ttl`, `prefixes.md`, `triplestore/sample_queries_v2.sparql`, `B`의 `auto_tagged_v0.ttl`, 라이브 COUNT 결과(128,836).
- **발표 팁**: 쿼리→결과 스크린샷을 `presentation/images/`에 캡처(이미 `kg_instance_love.png` 등 존재).

### 산출물 8 — GoF 디자인 패턴

- **방식**: 각자 **자기 코드에서 실제로 쓴 패턴**을 찾아 1~2개씩 발표(억지 끼워맞추기 금지).
- 예상 매핑(검증 필요):
  - **D(백엔드)**: Dependency Injection/Provider(FastAPI `Depends`), **Adapter**(SPARQL 클라이언트가 KG↔REST 변환), **Facade**(integration 래퍼), **Strategy**(캐시 on/off).
  - **C(Flutter)**: **Observer**(Riverpod 상태구독), **Singleton**(Provider), **Repository/Factory**(api_client 모델 생성).
  - **A(KG)**: **Builder**(트리플 생성), **Composite**(SKOS 장르 계층).
  - **B(ML)**: **Strategy**(모델 교체), **Template Method**(학습 파이프라인 공통 골격).
- **LLM 프롬프트(각자)**:
  ```
  아래 내 소스 코드를 분석해, 실제로 적용된 GoF 디자인 패턴을 찾아라.
  - 패턴마다: ① 패턴명/분류(생성/구조/행위) ② 적용 위치(파일:클래스) ③ 코드 근거 발췌
    ④ 이 패턴을 쓴 이유 ⑤ UML 클래스 다이어그램(mermaid classDiagram).
  - 억지로 끼워맞춘 것이 아니라 코드에 실제 존재하는 것만. 확신 없으면 '후보'로 표시.
  [첨부: 본인 폴더의 핵심 소스 2~3개]
  ```
- **제시 자료**: 각자 자기 폴더 핵심 소스(D=`api/deps.py`·`sparql_client.py`, C=`lib/services/*`·`providers`, A=트리플 빌더, B=학습 스크립트).
- **검수**: PM이 4인 결과를 모아 중복 제거 + GoF 23개 중 어디에 해당하는지 분류표로 통합.

---

## 공통 운영 규칙

1. **격리 원칙(AGENTS.md §3.2)**: 각자 자기 폴더 산출물만 생성. 일정 산출물(1~4)·통합본은 PM이 `pm-agent/presentation/`에 모은다.
2. **완료 보고**: 각 산출물 완성 시 `<agent>/completed/YYYY-MM-DD_<task>.md` 작성 → PM이 `TODO_LIST.md` 갱신.
3. **정직 고지**: 미구현(그래프 시각화 위젯/자연어→SPARQL/Redis 실연결/PostgreSQL 영구저장)은 산출물에 "예정"으로 표기. 실측 수치만 자랑.
4. **LLM 질의 3원칙**: ① 항상 실제 파일을 첨부(추측 금지) ② 출력 형식(표/mermaid)을 명시 ③ 계산물(CPM·비용산정)은 사람이 재검산.
5. **시각화 통일**: 다이어그램은 mermaid로 일관, 발표 HTML(`우수작품_발표자료.html`)에 임베드.
