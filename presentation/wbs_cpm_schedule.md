# Moodia WBS 및 CPM 일정 분석

> 작성일: 2026-06-01  
> 작성 목적: 폴더 내 Moodia 앱 산출물을 기준으로 수행한 작업과 수행할 작업을 WBS로 정리하고, 첨부 CPM 활동 목록의 ES/EF/LS/LF/ST 및 임계 경로를 산정한다.  
> 참고: 현재 저장소의 최신 통합 근거는 `midterm/README.md`(2026-05-10), `pm-agent/status_reports/2026-05-09_status.md`, `midterm/sprint_3/01_sprint_backlog.md`, `midterm/sprint_3/05_next_sprint.md`이다. 2026-06-01 기준 4차 스프린트 계획 기간(2026-05-13~2026-05-20)은 이미 지났지만, 저장소에 남은 최신 계획 문서이므로 "수행할 작업"은 해당 계획과 미완료 항목을 기준으로 정리했다.

---

## 1. WBS(Work Breakdown Structure)

### 1.1 프로젝트 범위

Moodia는 사용자가 노래를 검색하고, 곡의 감정·가사 주제·아티스트·앨범·장르 관계를 지식그래프로 탐색하며, 마음에 드는 곡을 보관하거나 플레이리스트로 관리하는 음악 검색 서비스이다. 따라서 WBS는 개발 담당 조직이 아니라 사용자가 앱에서 이용하는 서비스 기능을 기준으로 분해한다.

### 1.2 WBS 요약

| WBS | 서비스 카테고리 | 사용자 관점 목적 | 주요 기능 묶음 |
|---|---|---|---|
| 1.0 | 사용자 계정 서비스 | 사용자가 안전하게 가입·로그인하고 본인 정보를 관리한다 | 회원가입, 로그인, 로그아웃, 토큰 갱신, 마이페이지, 프로필 조회/수정 |
| 2.0 | 홈·음악 콘텐츠 탐색 서비스 | 사용자가 앱 첫 화면에서 곡·아티스트·앨범 정보를 둘러본다 | 스플래시, 홈, 인기곡, 곡 상세, 아티스트 상세, 앨범 상세 |
| 3.0 | 음악 검색·자동완성 서비스 | 사용자가 원하는 노래를 키워드·필터·자연어로 찾는다 | 키워드 검색, 장르/감정/연도 필터, 자동완성, 자연어 검색 |
| 4.0 | 지식그래프 탐색 서비스 | 사용자가 곡과 음악 요소 사이의 관계를 그래프로 탐색한다 | 1-hop/3-hop 탐색, 노드 상세, 관계 조회, 경로/그래프 시각화 |
| 5.0 | 감정·가사 분석 서비스 | 사용자가 곡의 감정, 가사 주제, 문장 단위 분석 결과를 확인한다 | Mood 태그, Lyrics Theme, 문장 감정 분석, 자동 태깅 결과 표시 |
| 6.0 | 개인 보관함·플레이리스트 서비스 | 사용자가 좋아하는 곡을 저장하고 재사용 가능한 목록으로 관리한다 | 즐겨찾기, 플레이리스트 생성/조회/수정/삭제, Like 탭 |
| 7.0 | 데이터·운영 관리 시스템 | 서비스가 최신 음악 데이터와 KG 품질을 유지한다 | 실데이터 ETL, RDF 변환, KG 적재, SHACL 검증, 관리자 큐레이션 |
| 8.0 | 공통 품질·보안 시스템 | 사용자가 빠르고 안정적인 서비스를 이용한다 | JWT 보안, Redis 캐시, PostgreSQL 저장, 부하 테스트, API 계약 관리 |

### 1.3 상세 WBS

| WBS ID | 서비스/기능 | 세부 기능 및 시스템 | 상태 | 산출물/근거 |
|---|---|---|:--:|---|
| 1.1 | 사용자 계정-회원가입 | 이메일/비밀번호 입력, 회원 정보 등록, 중복 계정 방지, 비밀번호 bcrypt 해시 저장 | 완료 | `D_backend-agent/api/routers/auth.py`, `auth/hash.py`, `C_frontend-agent/moodia_app/lib/screens/signup_screen.dart` |
| 1.2 | 사용자 계정-로그인 | 사용자 인증, Access/Refresh 토큰 발급, 로그인 실패 처리, Flutter 인증 화면 | 완료 | `D_backend-agent/auth/jwt.py`, `auth/lockout.py`, `C_frontend-agent/moodia_app/lib/screens/login_screen.dart` |
| 1.3 | 사용자 계정-세션 관리 | 로그아웃, 토큰 갱신, 인증 사용자 확인, API 요청 인증 헤더 처리 | 완료 | `D_backend-agent/api/deps.py`, `C_frontend-agent/moodia_app/lib/services/auth_service.dart` |
| 1.4 | 사용자 계정-마이페이지 | 내 정보 조회, 프로필 화면, 사용자 정보 수정 화면 흐름 | 완료 | `C_frontend-agent/moodia_app/lib/screens/mypage_screen.dart`, `user_profile_screen.dart` |
| 2.1 | 홈·탐색-앱 진입 | 스플래시 화면, 기본 라우팅, 홈 화면 진입 | 완료 | `splash_screen.dart`, `home_screen.dart`, `routes/app_router.dart` |
| 2.2 | 홈·탐색-추천/인기 콘텐츠 | 홈 피드, 인기곡 목록, 곡 카드 조회 | 완료/진행 | `D_backend-agent/api/routers/home.py`, `popular.py` |
| 2.3 | 홈·탐색-곡 상세 | 곡 제목, 아티스트, 앨범, 장르, 발매연도, 커버 등 메타데이터 조회 | 완료 | `song_detail_screen.dart`, `D_backend-agent/api/routers/songs.py`, `api/schemas/song.py` |
| 2.4 | 홈·탐색-아티스트/앨범 상세 | 아티스트별 곡, 앨범별 곡, 관련 음악 정보 조회 | 완료/진행 | `artist_screen.dart`, `album_screen.dart`, `api/routers/album_artist.py` |
| 3.1 | 음악 검색-키워드 검색 | 곡명·아티스트·앨범·가사 주제 기반 검색 결과 조회 | 완료 | `D_backend-agent/api/routers/search.py`, `search_screen.dart` |
| 3.2 | 음악 검색-필터 검색 | 장르, 감정, 연도, 아티스트 등 조건 기반 검색 | 완료/진행 | `D_backend-agent/api/schemas/search.py`, `sample_queries_v2.sparql` |
| 3.3 | 음악 검색-자동완성 | 검색어 입력 중 전방 일치 후보 제공, 300ms 목표 debounce | 진행 | `D_backend-agent/api/routers/autocomplete.py`, 4차 C-4-2 |
| 3.4 | 음악 검색-자연어 검색 | "60년대 록 슬픈 곡" 같은 문장을 SPARQL로 변환해 검색 | 예정 | 4차 A-4-5, D-4-2 |
| 4.1 | 지식그래프-곡 관계 조회 | 곡과 아티스트, 앨범, 장르, 감정, 가사 주제 관계 조회 | 완료 | `A_kg-agent/ontology/moodia_v2.ttl`, `sample_queries_v2.sparql` |
| 4.2 | 지식그래프-그래프 탐색 | 선택한 곡에서 1-hop 또는 3-hop 관계 노드 탐색 | 완료/진행 | `D_backend-agent/api/routers/explore.py`, `graph_lib_choice.md` |
| 4.3 | 지식그래프-그래프 시각화 | 노드와 엣지를 화면에 표시하고 곡 상세에서 관계를 탐색 | 진행/예정 | `C_frontend-agent/moodia_app/lib/screens/song_detail_screen.dart`, 4차 C-4-3 |
| 4.4 | 지식그래프-경로/관계 설명 | 유사곡, 영향을 준 아티스트, 작곡가, 장소·이벤트 언급 관계 설명 | 예정 | P2/P3 후속, `midterm/midterm_presentation/02_product_backlog_mapping.md` |
| 5.1 | 감정·가사-Mood 태그 | 곡의 기쁨/슬픔/분노/불안/상처/당황 감정 태그 조회 | 완료 | `A_kg-agent/ontology/auto_tagged_v0.ttl`, `B_ml-kg-support-agent/experiments/ensemble_results/summary.md` |
| 5.2 | 감정·가사-Lyrics Theme | 사랑, 이별, 꿈 등 가사 주제 태그 조회 | 완료/진행 | `lyrics_theme_classifier.py`, `lyrics_theme_tagged.jsonl` |
| 5.3 | 감정·가사-문장 단위 분석 | 가사 문장별 감정 추론 결과 생성·검증 | 진행 | `B_ml-kg-support-agent/data_expansion/v3/*` |
| 5.4 | 감정·가사-자동 태깅 품질관리 | pseudo-labeling 보강, 라벨별 임계치 조정, IAA 100건 평가 | 예정 | 4차 B-4-1, B-4-5 |
| 6.1 | 개인 보관함-즐겨찾기 | 곡 좋아요 등록/삭제/조회, 보관함 탭 표시 | 진행/예정 | `D_backend-agent/api/routers/favorites.py`, `favorites_screen.dart` |
| 6.2 | 개인 보관함-플레이리스트 | 플레이리스트 생성/조회/수정/삭제, 곡 추가/삭제 | 진행/예정 | `D_backend-agent/api/routers/playlists.py`, `playlist_screen.dart` |
| 6.3 | 개인 보관함-사용자 활동 저장 | 사용자별 즐겨찾기·플레이리스트를 DB에 저장하고 재로그인 후 복원 | 예정 | 4차 D-4-1, D-4-4 |
| 7.1 | 운영 관리-실데이터 수집 | 멜론 2019~2023 실데이터 수집 및 100곡 이상 적재 | 예정 | 4차 A-4-3 |
| 7.2 | 운영 관리-KG 적재/검증 | JSON→RDF 변환, Fuseki/TDB2 적재, SHACL 제약 검증 | 완료/예정 | `triplestore/*`, 4차 A-4-1, A-4-2 |
| 7.3 | 운영 관리-관리자 큐레이션 | 관리자 곡 등록, 커버/발매일 보정, KG 재동기화 | 진행 | `D_backend-agent/api/routers/admin_curate.py`, `curation/*` |
| 8.1 | 공통 시스템-보안 | JWT, 비밀번호 해시, 로그인 잠금, 민감정보 환경변수 관리 | 완료 | `D_backend-agent/auth/*`, `D_backend-agent/README.md` |
| 8.2 | 공통 시스템-성능 | Redis 캐시, 검색 응답 1.5s/95pct, 자동완성 300ms 목표 | 진행/예정 | `D_backend-agent/integration/cache.py`, 4차 D-4-5, D-4-6 |
| 8.3 | 공통 시스템-API 계약 | Flutter와 FastAPI 간 요청/응답 모델, OpenAPI 계약 유지 | 완료/진행 | `D_backend-agent/api/openapi.md`, `C_frontend-agent/moodia_app/lib/api/*` |

---

## 2. CPM 네트워크 활동 목록

아래 CPM 활동은 1장의 사용자 기능형 WBS를 기반으로 재구성했다. 즉, 개발 담당 영역이 아니라 사용자가 실제로 이용하는 기능이 어떤 순서로 완성되어야 하는지를 기준으로 활동망을 구성했다. 기간 단위는 "주"이며, 프로젝트 시작 시점을 0주로 둔다.

| 작업 | WBS 매핑 | 작업 설명 | 선행 작업 | 소요 기간(주) |
|---|---|---|---|---:|
| A | 1.0~8.0 | 사용자 관점 서비스 범위 정의 및 기능 요구사항 정리 | - | 1 |
| B | 1.0 | 사용자 계정 서비스: 회원가입, 로그인, 로그아웃, 토큰 갱신, 마이페이지 | A | 2 |
| C | 2.0 | 홈·음악 콘텐츠 탐색 서비스: 스플래시, 홈, 인기곡, 곡/아티스트/앨범 상세 | A | 2 |
| D | 7.0 | 음악 데이터·KG 운영 기반: 메타데이터 수집, RDF 변환, Fuseki 적재 | A | 2 |
| E | 3.1~3.3 | 키워드 검색·필터 검색·자동완성 서비스 | D | 2 |
| F | 4.0 | 지식그래프 탐색 서비스: 관계 조회, 1-hop/3-hop 탐색, 그래프 시각화 | D | 3 |
| G | 5.0 | 감정·가사 분석 서비스: Mood, Lyrics Theme, 문장 감정 분석, 자동 태깅 | D | 3 |
| H | 6.0 | 개인 보관함·플레이리스트 서비스: 즐겨찾기, 플레이리스트 CRUD, 사용자 활동 저장 | B, E | 3 |
| I | 3.4 | 자연어 음악 검색 서비스: 자연어 입력을 SPARQL로 변환해 검색 | E, F, G | 3 |
| J | 2.3~2.4, 4.3 | 곡 상세 통합 화면: 메타데이터, 감정 태그, KG 그래프를 한 화면에 표시 | C, E, F, G | 2 |
| K | 1.0~6.0 | 사용자 시나리오 E2E 검증: 가입/로그인 → 검색 → 상세/KG → 보관함 | H, I, J | 2 |
| L | 8.0 | 공통 품질·보안 시스템: JWT 보안, Redis 캐시, PostgreSQL 저장, API 계약 | D, G | 2 |
| M | 8.0 | 성능·통합 검증: 검색 1.5s/95pct, 자동완성 300ms, 부하 테스트 | K, L | 2 |
| N | 1.0~8.0 | 최종 서비스 산출물 정리: 데모 시나리오, 발표 자료, status report | M | 1 |

### 2.1 네트워크 관계

```mermaid
flowchart LR
  A["A 서비스 범위/요구사항 (1주)"] --> B["B 사용자 계정 서비스 (2주)"]
  A --> C["C 홈/콘텐츠 탐색 (2주)"]
  A --> D["D 데이터/KG 운영 기반 (2주)"]
  D --> E["E 검색/자동완성 (2주)"]
  D --> F["F 지식그래프 탐색 (3주)"]
  D --> G["G 감정/가사 분석 (3주)"]
  B --> H["H 보관함/플레이리스트 (3주)"]
  E --> H
  E --> I["I 자연어 검색 (3주)"]
  F --> I
  G --> I
  C --> J["J 곡 상세 통합 화면 (2주)"]
  E --> J
  F --> J
  G --> J
  H --> K["K 사용자 시나리오 E2E (2주)"]
  I --> K
  J --> K
  D --> L["L 품질/보안 공통 시스템 (2주)"]
  G --> L
  K --> M["M 성능/통합 검증 (2주)"]
  L --> M
  M --> N["N 최종 산출물 정리 (1주)"]
```

---

## 3. CPM 계산 과정

### 3.1 Forward Pass: ES, EF 산정

계산식은 다음과 같다.

- 선행 작업이 없으면 `ES = 0`
- `EF = ES + Duration`
- 선행 작업이 여러 개이면 `ES = max(선행 작업들의 EF)`

| 작업 | 선행 작업 | Duration | ES | EF | 산정 근거 |
|---|---|---:|---:|---:|---|
| A | - | 1 | 0 | 1 | 시작 작업 |
| B | A | 2 | 1 | 3 | A의 EF 1 |
| C | A | 2 | 1 | 3 | A의 EF 1 |
| D | A | 2 | 1 | 3 | A의 EF 1 |
| E | D | 2 | 3 | 5 | D의 EF 3 |
| F | D | 3 | 3 | 6 | D의 EF 3 |
| G | D | 3 | 3 | 6 | D의 EF 3 |
| H | B, E | 3 | 5 | 8 | max(3, 5) |
| I | E, F, G | 3 | 6 | 9 | max(5, 6, 6) |
| J | C, E, F, G | 2 | 6 | 8 | max(3, 5, 6, 6) |
| K | H, I, J | 2 | 9 | 11 | max(8, 9, 8) |
| L | D, G | 2 | 6 | 8 | max(3, 6) |
| M | K, L | 2 | 11 | 13 | max(11, 8) |
| N | M | 1 | 13 | 14 | M의 EF 13 |

Forward Pass 결과, 전체 프로젝트의 최소 완료 기간은 N의 EF인 14주이다.

### 3.2 Backward Pass: LS, LF 산정

계산식은 다음과 같다.

- 마지막 작업은 `LF = 프로젝트 완료 기간`
- `LS = LF - Duration`
- 후속 작업이 여러 개이면 `LF = min(후속 작업들의 LS)`

| 작업 | 후속 작업 | Duration | LS | LF | 산정 근거 |
|---|---|---:|---:|---:|---|
| N | - | 1 | 13 | 14 | 프로젝트 완료 시점 14 |
| M | N | 2 | 11 | 13 | N의 LS 13 |
| L | M | 2 | 9 | 11 | M의 LS 11 |
| K | M | 2 | 9 | 11 | M의 LS 11 |
| J | K | 2 | 7 | 9 | K의 LS 9 |
| I | K | 3 | 6 | 9 | K의 LS 9 |
| H | K | 3 | 6 | 9 | K의 LS 9 |
| G | I, J, L | 3 | 3 | 6 | min(6, 7, 9) |
| F | I, J | 3 | 3 | 6 | min(6, 7) |
| E | H, I, J | 2 | 4 | 6 | min(6, 6, 7) |
| D | E, F, G, L | 2 | 1 | 3 | min(4, 3, 3, 9) |
| C | J | 2 | 5 | 7 | J의 LS 7 |
| B | H | 2 | 4 | 6 | H의 LS 6 |
| A | B, C, D | 1 | 0 | 1 | min(4, 5, 1) |

### 3.3 Slack Time 및 임계 경로

Slack Time(ST)은 `ST = LS - ES = LF - EF`로 계산한다. ST가 0인 작업은 지연 여유가 없으며, 이 작업들의 연결 경로가 임계 경로이다.

| 작업 | Duration | ES | EF | LS | LF | ST | 임계 작업 여부 |
|---|---:|---:|---:|---:|---:|---:|:--:|
| A | 1 | 0 | 1 | 0 | 1 | 0 | O |
| B | 2 | 1 | 3 | 4 | 6 | 3 | - |
| C | 2 | 1 | 3 | 5 | 7 | 4 | - |
| D | 2 | 1 | 3 | 1 | 3 | 0 | O |
| E | 2 | 3 | 5 | 4 | 6 | 1 | - |
| F | 3 | 3 | 6 | 3 | 6 | 0 | O |
| G | 3 | 3 | 6 | 3 | 6 | 0 | O |
| H | 3 | 5 | 8 | 6 | 9 | 1 | - |
| I | 3 | 6 | 9 | 6 | 9 | 0 | O |
| J | 2 | 6 | 8 | 7 | 9 | 1 | - |
| K | 2 | 9 | 11 | 9 | 11 | 0 | O |
| L | 2 | 6 | 8 | 9 | 11 | 3 | - |
| M | 2 | 11 | 13 | 11 | 13 | 0 | O |
| N | 1 | 13 | 14 | 13 | 14 | 0 | O |

### 3.4 최종 결과

- 프로젝트 최소 완료 기간: 14주
- 임계 경로 1: A → D → F → I → K → M → N
- 임계 경로 2: A → D → G → I → K → M → N
- 임계 경로 기간 합계: 1 + 2 + 3 + 3 + 2 + 2 + 1 = 14주
- 지연 관리 우선순위: A, D, F, G, I, K, M, N은 ST가 0이므로 1주라도 지연되면 전체 프로젝트 완료일이 동일하게 지연된다.

---

## 4. 일정 관리 시사점

1. 사용자 관점 WBS에서 전체 일정은 데이터·KG 운영 기반(D), 지식그래프 탐색(F), 감정·가사 분석(G), 자연어 검색(I), 사용자 시나리오 E2E(K), 성능·통합 검증(M)이 결정한다.
2. 회원가입·로그인(B), 홈·콘텐츠 탐색(C), 키워드 검색·자동완성(E), 보관함·플레이리스트(H), 곡 상세 통합 화면(J), 공통 품질·보안 시스템(L)은 여유 시간이 있으나 최종 사용자 시나리오 전에는 완료되어야 한다.
3. B, C, E, H, J, L은 각각 3주, 4주, 1주, 1주, 1주, 3주의 여유 시간이 있으므로 일정 리스크가 생기면 해당 비임계 기능의 인력·검증 일정을 조정할 수 있다.
