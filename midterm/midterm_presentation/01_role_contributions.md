# 중간 발표 — 역할별 진행 사항 및 산출물

> **대상**: 4인 + PM 중간 발표 (3차 스프린트 종료 시점)
> **기준일**: 2026-05-06 (Sprint Review 직후)
> **출처**: 각 에이전트 `completed/*.md` + `pm-agent/status_reports/*.md` + `pm-agent/presentation/role_contributions.md`

---

## 0. 한눈에 보기 (4인 + PM)

| 역할 | 담당 | 주 산출물 (3차 종료 기준) | 핵심 수치 |
|---|---|---|---|
| **A (KG)** | 최현정 | OWL 2 + SKOS 온톨로지 v2 + Fuseki 라이브 + sample_data 적재 | 11 클래스, 15 관계, **3,055 트리플** |
| **B (ML)** | 전수현 | Q1~Q5 자율 실행 (5 PLM × 3 seeds + 앙상블 3종 + Pseudo-label) | best F1 **0.861** |
| **C (Front)** | 이정우 | Flutter 앱 7화면 + Web 빌드 + graphview 라이브러리 선정 | 36 MB Web 빌드, port 8080 |
| **D (Back)** | 최미령 | FastAPI 7 라우터·20 엔드포인트 + JWT + SPARQL 클라이언트 | 검색 응답 **48.5 ms** |
| **PM** | 전수현 | TODO_LIST + 3차 sprint plan + 기여 매트릭스 + 데모 스크립트 + 본 중간 발표 자료 | 3차 종료 22/28 (78.6%) 완료 |

---

## 1. A (KG / 최현정)

### 1.1 What — 무엇을 했는가

#### v1 → v2 온톨로지 진화

| 버전 | 변경 |
|---|---|
| **v1.0.0** (2026-04-30) | 7 클래스, 8 ObjectProperty, 9 DataProperty 정의 |
| **v1.1.0** (2026-05-04) | M01 수정 — `ms:hasLyricsTheme`, `ms:hasEra` 속성 추가 |
| **v2.0.0** (2026-05-04) | NER 4 신규 클래스 (Person/Agency/Place/Event) + 5 신규 ObjectProperty |

#### Apache Jena Fuseki 5.4.0 라이브 가동

- 모드: `--port 3030 --mem --update /moodia` (in-memory, 4차에 TDB2 전환 예정)
- PID: 493676
- 헬스체크: `http://localhost:3030/$/ping` 200 OK

#### 데이터 적재

- 6개 Turtle 파일 → HTTP POST `/moodia/data?default` → **3,055 트리플 누적**
- 핵심: 한국 가요 15곡 가상 인스턴스 + 365 LyricSentence 자동 태깅

#### SPARQL 쿼리 13종 + 검증

- Q1~Q8 (v1) + Q9~Q13 (v2 NER 활용) + 정합 5종 (S1~S5)
- 모두 라이브 실행 검증 → `triplestore/run/query_results/*.json`

### 1.2 Why — 왜 했는가

- C↔D 검색·탐색의 **단일 진실 원천(KG)** 구축
- B의 자동 태깅 결과를 통합할 수 있는 **타입드 그래프** 제공
- D 백엔드 SPARQL 호출의 **계약된 prefix·schema** 확립

### 1.3 산출물 위치 (증빙)

| 산출물 | 경로 |
|---|---|
| 온톨로지 v2 | `A_kg-agent/ontology/moodia_v2.ttl` |
| URI/prefix 정책 | `A_kg-agent/ontology/prefixes.md` |
| KG 구조 명세 | `A_kg-agent/ontology/KG_STRUCTURE.md` |
| CHANGELOG | `A_kg-agent/ontology/CHANGELOG.md` |
| NER 연구 | `A_kg-agent/ontology/ner_taxonomy_research.md` |
| 한국 가요 15곡 | `A_kg-agent/ontology/sample_data_v2_korean.ttl` |
| 자동 태깅 트리플 | `A_kg-agent/ontology/auto_tagged_v0.ttl` |
| SPARQL 쿼리 v2 | `A_kg-agent/triplestore/sample_queries_v2.sparql` |
| Fuseki 운영 가이드 | `A_kg-agent/triplestore/run/README.md` |
| 시작/중지 스크립트 | `A_kg-agent/triplestore/run/{start,stop}_fuseki.sh` |
| 검증 종합 보고서 | `A_kg-agent/verification/2026-05-09_kg_verification.md` |
| 학술 비판 보고서 | `A_kg-agent/verification/2026-05-09_kg_critical_review.md` |
| 완료 보고 v1 | `A_kg-agent/completed/2026-05-08_ontology_v1.md` |
| 완료 보고 v2 | `A_kg-agent/completed/2026-05-09_ontology_v2.md` |
| 완료 보고 Fuseki | `A_kg-agent/completed/2026-05-08_fuseki_running.md` |

---

## 2. B (ML·KG 서포트 / 전수현)

### 2.1 What — 무엇을 했는가

> **Q5 → Q1 → Q2 → Q3 → Q4** 순서로 **autopilot 자율 실행** (단일 보고서로 통합)

#### Q5 — 6-class 변환

- 입력: `lyrics_sentence_emotion.jsonl` (3,436)
- 출력: `data_expansion/v1/seed_6class.jsonl` (3,431, 중립 5건 제거)
- 라벨 분포: 분노 500 / 슬픔 531 / 불안 384 / 상처 478 / 당황 435 / 기쁨 1,103

#### Q1 — Korean EDA 7.07× 증강

- 도구: koeda 0.0.4 (Okt 형태소 분석기) + SR/RI/RS/RD (alpha=0.1)
- 클래스 균형: 소수 라벨일수록 더 많은 증강 (max 5×)
- 출력: `data_expansion/v2/seed_eda_expanded.jsonl` (24,246)

#### Q2 — Baseline 평가 (5 PLM × 3 seeds)

| 모델 | F1 macro (mean ± std) | Accuracy |
|---|---:|---:|
| deberta-v3 | 0.713 ± 0.038 | 0.751 |
| klue-bert | 0.740 ± 0.046 | 0.773 |
| kcbert | 0.821 ± 0.027 | 0.839 |
| koelectra | 0.835 ± 0.032 | 0.854 |
| **klue-roberta** | **0.855 ± 0.019** ★ | **0.869** |

#### Q3 — 앙상블 3종 비교 (3 seeds 평균)

| 기법 | Macro F1 | 단일 best 대비 |
|---|---:|---:|
| A Uniform Soft Voting | 0.858 ± 0.029 | +0.3%p |
| B Model-Weighted | 0.860 ± 0.028 | +0.5%p |
| **C Per-Emotion-Weighted** | **0.861 ± 0.028** ★ | +0.6%p |

> 전체 **best F1 = 0.861** (Per-Emotion-Weighted Soft Voting)

#### Q4 — Pseudo-labeling 1차 (편향 발견)

- 후보 5,000 / 통과 1,028 (20.6%, 임계 0.8)
- ⚠️ **기쁨 92.5% 편향** — 가사 외 텍스트(영화 리뷰, 트윗) 혼입 → 4차 보강

#### 자동 태깅 KG 인계

- best 앙상블 → 365 가사 문장 → Mood + LyricsTheme 트리플 → A의 `auto_tagged_v0.ttl` (2,193 트리플)

### 2.2 Why — 왜 했는가

- KG `ms:hasMood` / `ms:hasLyricsTheme` 자동 태깅 정확도 ↑
- KIIT 논문 P0~P6 학술 baseline 확보
- 가사 도메인 데이터 부족 → EDA 증강으로 학습 데이터 7배 확보

### 2.3 산출물 위치

| 산출물 | 경로 |
|---|---|
| 시드 통계 보고서 | `B_ml-kg-support-agent/data_expansion/v1/statistics_report.md` |
| 라벨링 가이드라인 v1 | `B_ml-kg-support-agent/data_expansion/v1/guideline.md` |
| 6-class 시드 | `B_ml-kg-support-agent/data_expansion/v1/seed_6class.jsonl` |
| EDA 증강 데이터 | `B_ml-kg-support-agent/data_expansion/v2/seed_eda_expanded.jsonl` |
| Q1 EDA 보고서 | `B_ml-kg-support-agent/data_expansion/v2/q1_eda_report.md` |
| Pseudo-labeled 1차 | `B_ml-kg-support-agent/data_expansion/v3/pseudo_labeled.jsonl` |
| Q4 보고서 | `B_ml-kg-support-agent/data_expansion/v3/q4_pseudo_label_report.md` |
| Baseline 평가 결과 | `B_ml-kg-support-agent/experiments/baseline_results_n3.csv` |
| Per-emotion 결과 | `B_ml-kg-support-agent/experiments/per_emotion_results_n3.csv` |
| 앙상블 요약 | `B_ml-kg-support-agent/experiments/ensemble_results/summary.{csv,md}` |
| McNemar 결과 | `B_ml-kg-support-agent/experiments/ensemble_results/seed{42,123,2024}/mcnemar.json` |
| Q1~Q5 통합 완료 보고 | `B_ml-kg-support-agent/completed/2026-05-09_q1q2q3q4q5_execution.md` |

---

## 3. C (Flutter / 이정우)

### 3.1 What — 무엇을 했는가

#### Flutter 앱 스켈레톤 7화면

- splash (2초 자동 라우팅) → login → home → search → song_detail → playlist → mypage
- 모두 placeholder 위젯, 라우팅 흐름은 라이브 작동

#### 기술 스택 확정

| 항목 | 결정 | 근거 |
|---|---|---|
| 상태 관리 | flutter_riverpod 2.x | BloC 대비 보일러플레이트 최소 |
| 라우팅 | go_router 13.x | 선언형 + 딥링크 |
| 그래프 시각화 | graphview | 다양한 레이아웃 알고리즘 |
| JWT 저장 | flutter_secure_storage | iOS Keychain / Android EncryptedSharedPreferences |
| HTTP | Dio + AuthInterceptor | 토큰 자동 갱신 |
| 테마 | Material 3 + 커스텀 ColorScheme | 핑크/오렌지 그라데이션 |

#### Web 빌드 라이브

- `flutter build web` → 36 MB 정적 빌드
- Python 정적 호스팅 (port 8080, PID 564197) → http://localhost:8080/

#### 디자인 토큰 (라이트·다크)

- `app_colors.dart`, `app_typography.dart`, `light_theme.dart`, `dark_theme.dart`
- 폰트 크기 / 그라데이션 색상 미세 조정 완료

### 3.2 Why — 왜 했는가

- D 백엔드 연동 전에 Flutter 프로젝트 구조 확립 → 이후 화면 구현이 일관성 있게 진행
- Web 빌드로 데모 시연 환경 즉시 확보 (실기기 없이 브라우저로 시연 가능)
- 브랜드 색상 토큰화로 디자인 변경 비용 최소화

### 3.3 산출물 위치

| 산출물 | 경로 |
|---|---|
| Flutter 앱 코드 | `C_frontend-agent/moodia_app/lib/` |
| pubspec.yaml | `C_frontend-agent/moodia_app/pubspec.yaml` |
| 라우팅 | `C_frontend-agent/moodia_app/lib/routes/app_router.dart` |
| 7개 화면 | `C_frontend-agent/moodia_app/lib/screens/*.dart` |
| API 클라이언트 | `C_frontend-agent/moodia_app/lib/services/api_client.dart` |
| 인증 서비스 | `C_frontend-agent/moodia_app/lib/services/auth_service.dart` |
| Song 모델 | `C_frontend-agent/moodia_app/lib/models/song.dart` |
| Web 빌드 | `C_frontend-agent/moodia_app/build/web/` |
| 디자인 결정 (5종) | `C_frontend-agent/design/{state_management, graph_lib_choice, tokens_light, tokens_dark, routing_map}.md` |
| 완료 보고 | `C_frontend-agent/completed/2026-05-08_app_skeleton.md` |

---

## 4. D (FastAPI / 최미령)

### 4.1 What — 무엇을 했는가

#### FastAPI 백엔드 7 라우터 / 20 엔드포인트

| 라우터 | 엔드포인트 |
|---|---|
| `/v1/auth` | signup, login, logout, refresh |
| `/v1/search` | GET (q + filters) |
| `/v1/autocomplete` | GET (prefix) |
| `/v1/explore` | GET /{node_id}?depth=1..3 |
| `/v1/songs` | GET /{id}, POST (admin) |
| `/v1/playlists` | GET, POST, GET/{id}, PUT, DELETE, POST/{id}/songs, DELETE/{id}/songs/{song_id} |
| `/v1/favorites` | GET, POST/{song_id}, DELETE/{song_id} |
| `/healthz` | GET |

#### 인증·보안

- JWT Access(15m) / Refresh(7d), HS256 서명
- bcrypt cost 12 (`auth/hash.py`)
- 5회 실패 잠금 10분 (`auth/lockout.py`)

#### KG 통합 (SPARQL Client)

- `integration/kg/sparql_client.py` — httpx + 파라미터 바인딩
- A의 Fuseki 호출 → JSON nodes/edges/songs로 변환

#### 라이브 검증

- `/v1/search?q=Dawn` → 응답 시간 **48.5 ms**, JSON 정상 반환

### 4.2 Why — 왜 했는가

- C 프론트엔드가 즉시 참조할 수 있는 API 계약(`openapi.md`) 확립
- Product Backlog 비기능 (검색 1.5s, 자동완성 300ms, JWT 15m/7d, bcrypt 12) 모두 반영
- KG와 ML 모델을 클라이언트로부터 추상화

### 4.3 산출물 위치

| 산출물 | 경로 |
|---|---|
| API 메인 | `D_backend-agent/api/main.py` |
| 설정 | `D_backend-agent/api/config.py` |
| 의존성 | `D_backend-agent/api/deps.py` |
| 7 라우터 | `D_backend-agent/api/routers/{auth,search,autocomplete,explore,songs,playlists,favorites}.py` |
| 스키마 | `D_backend-agent/api/schemas/{auth,search,song}.py` |
| **단일 API 계약** | `D_backend-agent/api/openapi.md` ★ |
| JWT | `D_backend-agent/auth/jwt.py` |
| Bcrypt | `D_backend-agent/auth/hash.py` |
| 잠금 | `D_backend-agent/auth/lockout.py` |
| SPARQL 클라이언트 | `D_backend-agent/integration/kg/sparql_client.py` |
| 캐시 데코레이터 | `D_backend-agent/integration/cache.py` |
| ML 클라이언트 | `D_backend-agent/integration/ml/client.py` |
| Dockerfile | `D_backend-agent/Dockerfile` |
| 의존성 | `D_backend-agent/requirements.txt` |
| 환경변수 예시 | `D_backend-agent/.env.example` |
| 완료 보고 | `D_backend-agent/completed/2026-05-08_backend_skeleton.md` |

---

## 5. PM (전수현)

### 5.1 What — 무엇을 했는가

| 산출물 | 경로 |
|---|---|
| 한국어 TODO_LIST (전체 트래킹) | `pm-agent/TODO_LIST.md` |
| 3차 스프린트 계획서 | `pm-agent/sprint_plans/sprint_3_plan.md` |
| 4인 기여 매트릭스 | `pm-agent/presentation/role_contributions.md` |
| 데모 시나리오 | `pm-agent/presentation/demo_script.md` |
| 중간 점검 보고서 (3종) | `pm-agent/status_reports/{2026-05-08_status, 2026-05-08_kg_verification, 2026-05-09_status}.md` |
| 초기 셋업 보고 | `pm-agent/completed/2026-05-08_initial_setup.md` |
| **본 midterm 폴더** | `sw_engineering/midterm/*` |

### 5.2 PM 핵심 결정·중계

| 일자 | 사항 | 결과 |
|---|---|---|
| 4/30 | prefix 합의 (ms: ontology, msd: data) | A·B·D 동의 |
| 5/1 | C-D 단일 API 계약 = `D openapi.md` | C·D 동의 |
| 5/4 | NER 4 신규 클래스 도입 (E08~E11) | A·B 동의 |
| 5/5 | 자동 태깅 결과 즉시 KG 인계 | B → A 인계 완료 |
| 5/6 | Q4 편향 4차 이월 | B 결정 |

---

## 6. 4인 협업 인터페이스 (3차 종료 시점)

| 인터페이스 | 단일 책임자 | 합의 문서 | 상태 |
|---|---|---|:--:|
| C ↔ D (REST) | D | `api/openapi.md` | ✅ 합의 완료 |
| D ↔ A (SPARQL) | A | `triplestore/endpoint_spec.md` | ✅ 합의 완료 |
| B → A (자동 태깅) | A | `ontology/auto_tagged_v0.ttl` 형식 | ✅ 합의 완료 |
| URI / prefix | A | `ontology/prefixes.md` | ✅ 합의 완료 |
| Mood ↔ B 라벨 매핑 | A + B | (4차 D2 합의 예정) | 🔄 |
| Song ↔ LyricSentence (`ms:partOf`) | A + B | (4차 추가 예정) | ⬜ |

---

## 7. 진행률 요약 (3차 스프린트)

```
A (KG)    [████████████████░░░░] 88% (7/8 완료, 1 진행 중)
B (ML)    [████████████████░░░░] 83% (5/6 완료, 1 진행 중 — Q4 보강)
C (Front) [██████████████░░░░░░] 71% (5/7 완료, 2 진행 중)
D (Back)  [████████████░░░░░░░░] 71% (5/7 완료, 1 진행 중, 1 4차 이월)
PM        [███████████████████░] 95% (TODO + plan + 매트릭스 + status + midterm)

전체     [██████████████████░░] 78.6% (22/28 완료)
```

---

## 8. 핵심 라이브 시연 가능 항목

| # | 시연 항목 | 발표자 | URL/명령 |
|---|---|---|---|
| 1 | Fuseki Workbench에서 SPARQL 직접 실행 | A | http://localhost:3030/ |
| 2 | `/v1/search?q=Dawn` 즉시 응답 (48.5 ms) | D | curl http://localhost:8003/v1/search?q=Dawn |
| 3 | Flutter Web 검색 화면 | C | http://localhost:8080/ |
| 4 | DESCRIBE msd:song_dawn_chaser → Turtle 그래프 | A | SPARQL Q8 |
| 5 | 자동 태깅 분포 (theme별 GROUP BY) | B | SPARQL GROUP BY |
| 6 | Q3 앙상블 best F1 0.861 | B | summary.csv |
