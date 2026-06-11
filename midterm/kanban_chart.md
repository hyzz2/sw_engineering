# Moodia 프로젝트 칸반 차트 (Kanban Board)

> **갱신일**: 2026-05-10
> **기준**: 1차·2차·3차 스프린트 종료 시점 + 4차 스프린트 신규 요구
> **출처**: [pm-agent/TODO_LIST.md](../pm-agent/TODO_LIST.md), [pm-agent/status_reports/2026-05-09_status.md](../pm-agent/status_reports/2026-05-09_status.md), [midterm/midterm_presentation/](midterm_presentation/), [midterm/sprint_3/05_next_sprint.md](sprint_3/05_next_sprint.md)
> **표기**: `[A]` KG · `[B]` ML · `[C]` Front · `[D]` Back · `[PM]` 관리

---

## 0. 진행 요약

| 컬럼 | 항목 수 |
|---|---:|
| ✅ **Done** (1·2·3차 누적 완료) | 32 |
| 🔄 **In Progress** (3차 마무리·합의 필요) | 4 |
| 📋 **To Do — 신규 요구 (사용자 지시)** | 2 |
| 📋 **To Do — 4차 스프린트 예정** | 27 |
| 📋 **To Do — 5·6차 후속** | 8+ |
| 🚧 **Blocked / Risk** | 3 |

```
Done       [████████████████████████████████░░░░░░░░░░░░] 32
In Progress[████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░] 4
To Do      [██████████████████████████████████████░░░░░░] 37+
```

---

## 1. ✅ Done — 완료된 작업

### 1.1 1차 스프린트 (2026-04-01 ~ 04-07)

| 카드 | 담당 | 산출물 |
|---|:--:|---|
| 요구사항 명세서 정리 | 전체 | `agile/1st_Sprint.pdf` |
| 스크럼 역할 분담 (PO/SM/A/B/C/D) | 전체 | — |
| Product Backlog 1차 작성 | 전체 | `project_topic/Product_Backlog.pdf` |
| Sprint Planning + 7회 스크럼 | 전체 | — |
| Melon API 데이터 수집처 조사 | A | — |
| MusicBrainz 후보 조사 | A | — |
| JWT 인증 API 구조 설계 | D | — |
| FastAPI/PostgreSQL 환경 구축 | D | — |
| 인트로(Splash) 2초 화면 | C | — |
| 메인 홈 가로 스크롤 UI | C | — |
| 마이페이지 / 프로필 UI | C | — |
| 화면 라우팅 흐름 연결 | C | — |

### 1.2 2차 스프린트 (2026-04-08 ~ 04-14)

| 카드 | 담당 | SP | 산출물 |
|---|:--:|:--:|---|
| 가사 데이터 통계 분석 (P1) | B | 5 | `data_expansion/v1/statistics_report.md` |
| 가사 반복 구간·후렴 식별 (P1) | B | 5 | (1차 보고서) |
| 형태소 분석기 비교 → Okt 채택 (P1) | B | 5 | — |
| 문장·토큰 단위 가사 전처리 (P1) | B | 8 | `seed_6class.jsonl` |
| 가사 도메인 클래스 계층 정의 (P2) | A | 8 | `Song`, `LyricSentence` |
| 가사 도메인 클래스 관계 정의 (P2) | A | 5 | — |
| 곡·아티스트·앨범 메타 외부 수집 (P2) | A | 5 | Melon sample |
| 사용자 계정 + 로그인/로그아웃 (P2) | D+C | 3 | `/v1/auth/*` |

### 1.3 3차 스프린트 (~ 2026-05-09 시점)

#### A — 지식그래프
| 카드 | 산출물 |
|---|---|
| 온톨로지 v1.0.0 (7클래스 8관계) | `A_kg-agent/ontology/moodia_v1.ttl` |
| 온톨로지 v2.0.0 (NER 4 신규 클래스) | `A_kg-agent/ontology/moodia_v2.ttl` |
| URI/prefix 정책 문서화 | `A_kg-agent/ontology/prefixes.md` |
| Apache Jena Fuseki 5.4.0 라이브 (562 트리플) | `triplestore/run/` (PID 493676) |
| SPARQL 쿼리 13종 + 정합 5종 | `triplestore/sample_queries_v2.sparql` |
| SPARQL 엔드포인트 명세 | `triplestore/endpoint_spec.md` |
| 한국 가요 15곡 sample_data 적재 | `sample_data_v2_korean.ttl` |

#### B — ML / KG 서포트
| 카드 | 결과 |
|---|---|
| 시드 통계·분포 보고 (3,431문장) | `data_expansion/v1/statistics_report.md` |
| 라벨링 가이드라인 v1 | `data_expansion/v1/guideline.md` |
| Q5 6-class 변환 (3,431) | `seed_6class.jsonl` |
| Q1 EDA 7.07배 증강 (24,246문장) | `data_expansion/v2/seed_eda_expanded.jsonl` |
| Q2 Baseline 5 PLM × 3 seeds | best klue-roberta F1 **0.855** |
| Q3 앙상블 3종 | best Per-Emo F1 **0.861** ★ |
| Q4 Pseudo-labeling 1차 | 1,028통과 (편향 발견 → 4차 보강) |
| 자동 태깅 365 LyricSentence → KG 인계 | `auto_tagged_v0.ttl` (2,193 트리플) |

#### C — 프론트엔드
| 카드 | 산출물 |
|---|---|
| Flutter 앱 스켈레톤 7화면 | `moodia_app/lib/screens/` |
| 라우팅 구조 확정 (go_router) | `lib/routes/app_router.dart` |
| 그래프 시각화 라이브러리 선정 | graphview |
| 디자인 토큰 (라이트·다크) | `design/tokens_*.md` |
| Flutter Web 빌드 라이브 (port 8080) | `build/web/` (36MB) |

#### D — 백엔드
| 카드 | 산출물 |
|---|---|
| FastAPI 7 라우터 / 20 엔드포인트 | `api/routers/*.py` |
| JWT Access 15m / Refresh 7d | `auth/jwt.py` |
| bcrypt cost 12 | `auth/hash.py` |
| 단일 API 계약(openapi.md) | `api/openapi.md` |
| SPARQL 클라이언트 | `integration/kg/sparql_client.py` |
| `/v1/search` 라이브 (응답 48.5 ms) | — |

#### PM
| 카드 | 산출물 |
|---|---|
| TODO_LIST 한국어 통합 트래킹 | `pm-agent/TODO_LIST.md` |
| 3차 스프린트 계획서 | `sprint_plans/sprint_3_plan.md` |
| 4인 기여 매트릭스 | `presentation/role_contributions.md` |
| 데모 시나리오 초안 | `presentation/demo_script.md` |
| 중간 점검 보고서 (2종) | `status_reports/2026-05-08*.md`, `2026-05-09_status.md` |
| 중간 발표 자료 (역할별·백로그 매핑) | `midterm/midterm_presentation/*.md` |

---

## 2. 🔄 In Progress — 진행 중

| 카드 | 담당 | 현황 | 다음 행동 |
|---|:--:|---|---|
| API 응답 구조(JSON) 최종 합의 | C+D | D `openapi.md` 기반 합의 진행 | C가 `api_client.dart` 자동 생성 후 합의 종료 |
| Mood 라벨 ↔ KG `ms:hasMood` 매핑 합의 | A+B | 옵션 (a)~(e) 중 (e) 1:1 + LyricsTheme 분리 추천 | 사용자 결정 대기 |
| Q4 도메인 편향 보강 | B | 기쁨 92.5% 편향 발견 | 가사 전용 소스 + 라벨별 차등 임계치로 재실행 |
| KG 정합성 후속 (verifier H01·M01·M02) | A | verifier 코멘트 반영 중 | ETL 파이프라인 안정화로 연결 |

---

## 3. 📋 To Do — 신규 사용자 요구 (★ 우선)

> **사용자 지시 (2026-05-10)** — 4차 스프린트에 다음 두 항목을 신규 P1로 편입.

### 3.1 카드 #N1 — 가사 어휘 클릭 세분화 (IG 반영)

| 항목 | 내용 |
|---|---|
| **목표** | 사용자가 가사 화면에서 단어를 탭했을 때, IG(Information Gain) 점수를 반영해 더 정밀한 의미·감정·KG 노드를 노출 |
| **담당** | C (UI 인터랙션) + B (IG 점수 산출) + A (KG 연결) + D (`/v1/lyric_token` 라우터) |
| **우선** | P1 |
| **예상 SP** | 13 (B 5 + C 5 + A 2 + D 1) |
| **세부 작업** | 1) B: 어휘별 IG 점수 계산 스크립트 (라벨 분포 기반)<br>2) B: 토큰별 감정·테마 기여도 JSON 산출 → KG 인계<br>3) A: Token 클래스에 `ms:informationGain` (xsd:decimal) 데이터 속성 추가<br>4) D: `/v1/lyric_token/{song_id}/{token_id}` 라우터 (IG·관련 노드 반환)<br>5) C: song_detail 화면에서 단어 탭 → 바텀시트로 IG·감정·관련 곡 표시<br>6) C: IG 상위 N% 단어 강조 표시(highlight) 옵션 |
| **DoD** | 가사 단어 탭 → 200ms 내 바텀시트 노출 + IG 상위 토큰 시각 강조 + KG 1-hop 관련 노드 ≥ 3개 표시 |
| **의존** | A 온톨로지 v2.1, B Q3 앙상블 best 모델, D openapi.md 갱신 |
| **리스크** | IG 산출 비용(전체 가사 코퍼스 사전 계산 필요) → 배치로 사전 계산 후 캐시 |

### 3.2 카드 #N2 — 장르별 검색 보완

| 항목 | 내용 |
|---|---|
| **목표** | 현재 `?genre=` 단일 필터를 SKOS `skos:broader` 계층 + 다중 장르 + 자동완성 + 가중치까지 확장 |
| **담당** | D (라우터/SPARQL) + A (SKOS 계층 검증) + C (UI 필터) + B (장르별 가중치) |
| **우선** | P1 |
| **예상 SP** | 13 (D 5 + A 3 + C 3 + B 2) |
| **세부 작업** | 1) A: 7장르 SKOS 계층 보완 (예: K-pop ⊃ K-ballad / K-dance / K-hiphop) + Genre 인스턴스 ≥ 20개로 확장<br>2) D: `/v1/search` 다중 장르(`genres=k-pop,rock`) + 상위 장르 자동 포함 (`include_narrower=true`)<br>3) D: SPARQL `VALUES` + `skos:narrower*` 패턴으로 계층 검색<br>4) D: `/v1/genre/autocomplete?prefix=` 라우터 신설<br>5) B: Q3 best 앙상블로 장르별 mood 분포 사전 계산 → 장르 관련도 가중치<br>6) C: 검색 화면 장르 필터 칩(다중 선택) + 자동완성 칩 입력 UI<br>7) C: 장르 카드(브라우즈) 화면 — 상위 장르 선택 시 하위 장르 펼침 |
| **DoD** | 다중 장르 검색 95pct ≤ 1.5s + 자동완성 ≤ 300ms + 상위 장르 선택 시 하위 장르 곡 함께 검색됨 + Flutter UI 칩 다중 선택 라이브 |
| **의존** | A SKOS 계층, B 장르별 mood 분포, D openapi.md 갱신, C api_client.dart |
| **리스크** | 다중 장르 + N-hop 시 SPARQL 비용 ↑ → Redis TTL 5분 캐시 필수 |

---

## 4. 📋 To Do — 4차 스프린트 (2026-05-13 ~ 05-20, 기존 계획)

> 출처: [midterm/sprint_3/05_next_sprint.md](sprint_3/05_next_sprint.md). 위 신규 두 카드(#N1, #N2)와 함께 4차에 편입.

### 4.1 A — 지식그래프 (45 SP)

| ID | 카드 | 우선 | SP |
|---|---|:--:|:--:|
| A-4-1 | TDB2 영구 모드 + 백업/복원 스크립트 | P1 | 5 |
| A-4-2 | SHACL 제약 10종 (`pyshacl`) | P1 | 5 |
| A-4-3 | 멜론 2019~2023 ≥100곡 ETL → KG 적재 | P1 | 13 |
| A-4-4 | `ms:partOf` (LyricSentence → Song) | P1 | 3 |
| A-4-5 | LLM → SPARQL 프롬프트 5종 + few-shot | P1 | 8 |
| A-4-6 | sample_queries v3 — Q14~Q18 | P2 | 3 |
| A-4-7 | KG Embedding (TransE) PoC | P3 | 8 |

### 4.2 B — ML (32 SP)

| ID | 카드 | 우선 | SP |
|---|---|:--:|:--:|
| B-4-1 | Q4 보강 (가사 전용 + 차등 임계치) | P1 | 8 |
| B-4-2 | Q3 best 앙상블을 자동 태깅 분류기로 확정 | P1 | 3 |
| B-4-3 | KLUE-NER → KG mint (Person/Place 50+) | P1 | 8 |
| B-4-4 | LyricsTheme BERTopic 자동 발견 | P2 | 8 |
| B-4-5 | 자동 태깅 IAA 100건 수동 평가 | P2 | 5 |

### 4.3 C — 프론트엔드 (29 SP)

| ID | 카드 | 우선 | SP |
|---|---|:--:|:--:|
| C-4-1 | api_client.dart 마무리 + 에러 핸들링 | P1 | 3 |
| C-4-2 | 검색 화면 자동완성 debounce 300ms | P1 | 5 |
| C-4-3 | song_detail graphview 3-hop 시각화 | P1 | 8 |
| C-4-4 | 자연어 검색창 (LLM→SPARQL) UI | P1 | 5 |
| C-4-5 | 플레이리스트 CRUD UI 완성 | P2 | 5 |
| C-4-6 | 보관함(Like) 탭 화면 | P2 | 3 |

### 4.4 D — 백엔드 (39 SP)

| ID | 카드 | 우선 | SP |
|---|---|:--:|:--:|
| D-4-1 | PostgreSQL DB 모델 + Alembic | P1 | 8 |
| D-4-2 | LLM → SPARQL `/v1/nl_search` | P1 | 8 |
| D-4-3 | `/v1/explore` N-hop 캐시 | P1 | 5 |
| D-4-4 | 플레이리스트·즐겨찾기 실 로직 (PG) | P1 | 8 |
| D-4-5 | Redis 실연결 + TTL 5분 | P1 | 5 |
| D-4-6 | 부하 테스트 (100 동시, 1.5s/95pct) | P2 | 5 |

### 4.5 PM (10 SP)

| ID | 카드 | 우선 | SP |
|---|---|:--:|:--:|
| PM-4-1 | 디스크 모니터링 스크립트 | P3 | 2 |
| PM-4-2 | 4차 status report (D+0/+3/종료) | P1 | 3 |
| PM-4-3 | 5차 계획 초안 + 발표 자료 1차 | P2 | 5 |

---

## 5. 📋 To Do — 5·6차 스프린트 후속

| 카드 | 우선 | 비고 |
|---|:--:|---|
| RC2 KG Embedding 전면 적용 (TransE/ComplEx) | P3 | 4차 PoC 결과 기반 |
| L02 임베딩 의미 검색 | P2 | 벡터 검색 |
| L03 하이브리드 검색 (키워드+임베딩+그래프) | P3 | — |
| S02 Levenshtein 유사 철자 | P2 | 검색 보조 |
| G03 경로 쿼리 (Path query) | P2 | — |
| U04 경로 시각화 | P3 | graphview |
| U05 클러스터 시각화 | P3 | graphview |
| 최종 발표 자료 정비 (~2026-06-30) | P1 | 6차 |

---

## 6. 🚧 Blocked / Risk

| 항목 | 영향 | 상태 / 대응 |
|---|---|---|
| Linux toolchain (clang/ninja/gtk3) — desktop 빌드 불가 | 데스크톱 빌드 불가 | sudo 필요 → 보류 (Web/Android는 OK) |
| Q4 도메인 편향 (기쁨 92.5%) | Pseudo-labeling 품질 ↓ | B-4-1로 4차 해소 예정 |
| 디스크 잔여 5.9GB | 모델·이미지 추가 다운로드 시 부족 | PM-4-1 모니터링 스크립트로 가시화 |
| LLM API 비용·지연 (4차 신규) | 자연어 검색 응답 지연 | 캐시 우선 + few-shot 짧게 / 로컬 LLM 검토 |
| 멜론 크롤링 저작권 (4차 신규) | ETL 차질 | 메타데이터만 수집, 가사 본문은 sample 5곡 |

---

## 7. 마일스톤 (12주 로드맵)

| 단계 | 주차 | 핵심 산출물 | 상태 |
|---|---|---|:--:|
| 1단계 MVP | 1~4주 | SPARQL 엔드포인트 + 자연어 검색 MVP | 🔄 80% |
| 2단계 그래프 확장 | 5~8주 | 자동 태깅 KG + 인터랙티브 탐색 (★ #N1, #N2 포함) | 🔄 20% |
| 3단계 지능형 | 9~12주 | 추천 엔진 + 최종 발표 | ⬜ 10% |

---

## 8. 칸반 컬럼 요약 (Trello 스타일)

```
┌────────────────┬────────────────┬────────────────────┬─────────────────┐
│  📋 BACKLOG     │  ▶ TO DO        │  🔄 IN PROGRESS     │  ✅ DONE         │
│  (5·6차 후속)   │  (4차 + 신규)    │  (3차 마무리)       │  (1·2·3차 누적)  │
├────────────────┼────────────────┼────────────────────┼─────────────────┤
│ • RC2 Embedding │ ★ #N1 IG 클릭   │ • api_client.dart  │ • 온톨로지 v2    │
│ • L02 의미 검색 │ ★ #N2 장르 검색 │ • Mood 매핑 합의   │ • Fuseki 라이브  │
│ • L03 하이브리드│ • A-4-1 TDB2    │ • Q4 편향 보강     │ • F1 0.861       │
│ • S02 Levenshtein│• A-4-3 멜론 ETL│ • verifier 후속    │ • Flutter Web    │
│ • G03 경로 쿼리 │ • B-4-1 Q4 보강 │                    │ • FastAPI 7 라우터│
│ • U04 경로 시각화│• D-4-2 nl_search│                   │ • JWT + bcrypt   │
│ • U05 클러스터  │ • C-4-3 graphview│                   │ • 자동 태깅 365  │
│ • 최종 발표     │ • D-4-1 PostgreSQL│                  │ • 데모 스크립트  │
└────────────────┴────────────────┴────────────────────┴─────────────────┘
```

---

## 9. 다음 점검 일정

- 4차 D-day(2026-05-13)에 sprint_4 plan 확정 + 본 칸반 갱신
- 사용자가 "중간 보고해" 입력 시 즉시 본 차트 + 최신 status_report 요약 제공
- 4차 종료(2026-05-20)에 DoD 검증 → midterm 발표 자료 v2 갱신
