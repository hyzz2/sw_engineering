# Moodia 시스템 아키텍처 (KG 포함)

> **대상**: 3차 스프린트 종료 시점 (2026-05-06) 라이브 시스템
> **작성**: PM (4인 산출물 통합 — A/B/C/D)
> **출처**: `A_kg-agent/ontology/KG_STRUCTURE.md`, `D_backend-agent/api/openapi.md`, `pm-agent/status_reports/2026-05-09_status.md`

---

## 1. 한눈에 보기 (4-tier)

```
┌─────────────────────────────────────────────────────────────────────────┐
│                       사용자 (브라우저 / 모바일)                            │
└──────────────────────────────────┬──────────────────────────────────────┘
                                   │ HTTPS (port 8080)
                                   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  Tier 1: 클라이언트  ─  Flutter Web/Android 앱  (C 에이전트)                  │
│ ─────────────────────────────────────────────────────────────────────── │
│  Splash → Login → Home → Search → SongDetail → Playlist → MyPage         │
│    [Riverpod 상태] [go_router 라우팅] [graphview 그래프] [Dio HTTP]         │
│    [flutter_secure_storage: JWT Access(15m) / Refresh(7d)]               │
│  ▶ 라이브: http://localhost:8080/  (PID 564197, 36 MB 정적 빌드)            │
└──────────────────────────────────┬──────────────────────────────────────┘
                                   │ HTTPS (Bearer JWT)
                                   │ /v1/auth /v1/search /v1/autocomplete
                                   │ /v1/explore /v1/songs /v1/playlists
                                   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  Tier 2: 백엔드 API  ─  FastAPI (Python 3.11)  (D 에이전트)                  │
│ ─────────────────────────────────────────────────────────────────────── │
│  AuthRouter   (signup/login/logout/refresh, bcrypt cost 12)              │
│  SearchRouter (/v1/search → SPARQL 변환 + Redis 캐시)                       │
│  AutoComplete (/v1/autocomplete  ≤ 300 ms 목표)                           │
│  ExploreRouter(/v1/explore/{id}?depth=1..3)                               │
│  Songs / Playlists / Favorites                                            │
│                                                                           │
│  [JWT Service] [BcryptHash] [Lockout(5회/10분)]                           │
│  [SparqlClient (httpx + 파라미터 바인딩)] [Cache(Redis 데코레이터)]            │
│                                                                           │
│  ▶ 라이브 검색 응답 48.5 ms (목표 1.5 s 대비 30× 빠름)                          │
└─────────┬──────────────────┬───────────────────┬────────────────────────┘
          │                  │                   │
          │ SPARQL 1.1       │ Redis (TTL 5m)    │ PostgreSQL (계획)
          │ (HTTP)           │ (4차 실연결)         │ (4차 마이그레이션)
          ▼                  ▼                   ▼
┌─────────────────────┐ ┌────────────────┐ ┌────────────────────────┐
│  Tier 3: 지식그래프  │ │ Tier 3': 캐시   │ │ Tier 3'': 사용자 DB     │
│ ─────────────────── │ │ ─────────────  │ │ ─────────────────────  │
│ Apache Jena Fuseki  │ │  Redis 7.x     │ │  PostgreSQL 16          │
│ 5.4.0 (in-memory)   │ │  TTL 300s      │ │  users / playlists /    │
│ port 3030, /moodia  │ │                │ │  favorites / playlist_  │
│                     │ │                │ │  songs                  │
│ /moodia/sparql      │ │                │ │                         │
│ /moodia/data        │ │                │ │                         │
│ /$/ping             │ │                │ │                         │
│                     │ │                │ │                         │
│ ▶ 3,055 트리플       │ │                │ │                         │
│ ▶ 11 클래스          │ │                │ │                         │
│ ▶ 15 ObjectProperty │ │                │ │                         │
│ ▶ PID 493676        │ │                │ │                         │
└──────▲──────────────┘ └────────────────┘ └────────────────────────┘
       │ HTTP POST /data?default (Turtle)
       │ (자동 태깅 트리플 INSERT)
       │
┌──────┴──────────────────────────────────────────────────────────────────┐
│  Tier 4: ML 모델 (B 에이전트)                                              │
│ ─────────────────────────────────────────────────────────────────────── │
│  5 PLM 앙상블 (klue-roberta / koelectra / kcbert / klue-bert / deberta-v3)  │
│  Per-Emotion-Weighted Soft Voting (best F1 = 0.861)                       │
│                                                                           │
│  Pipeline: 가사 문장 → 5 PLM 추론 → Per-emo voting → emotion+confidence    │
│            → LyricsTheme 룰 매칭 → Triple-Builder → Fuseki INSERT          │
│                                                                           │
│  자동 태깅 결과 (3차 종료): 365 LyricSentence × Mood × LyricsTheme = 2,193 트│
│                                                                           │
│  conda env: sw_eng (torch 2.5.1+cu124, transformers 4.45.2, koeda 0.0.4)  │
│  GPU: NVIDIA RTX A6000 49 GB                                              │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. 데이터 흐름 (3가지 루프)

### 2.1 검색 루프 (실시간) — UC3

```
User 검색어 ──▶ Flutter Search ──▶ FastAPI /v1/search
                                       │
                       ┌───────────────┤
                       │ ① Redis 캐시   │
                       │   hit ──────▶ JSON 응답 (≈ 5 ms)
                       │   miss ──┐    │
                       │          ▼    │
                       │  ② SparqlClient.query(Q3/Q5)
                       │              │
                       │              ▼
                       │  Apache Jena Fuseki (3,055 트리플)
                       │              │
                       │              ▼
                       │  ③ JSON 변환 + Redis SET (TTL 300s)
                       │              │
                       └──────────────┴──▶ Flutter ──▶ 카드 리스트
                       (라이브 측정: 48.5 ms)
```

### 2.2 그래프 탐색 루프 (1-hop / N-hop) — UC6

```
곡 상세 화면 ──▶ /v1/explore/{node_id}?depth=1
                          │
                          ▼
            SparqlClient.n_hop()
                          │
                          ▼
            UNION 쿼리 (Q-C 패턴)
              { ?s ms:performedBy ?n }
              UNION
              { ?s ms:hasMood ?n }
              UNION
              { ?s ms:hasGenre ?n }
              ... (15 ObjectProperty)
                          │
                          ▼
              nodes / edges JSON
                          │
                          ▼
            graphview 위젯 (Flutter)
              인터랙티브 노드 클릭 → 재귀 호출
```

### 2.3 자동 태깅 루프 (배치) — UC13

```
B의 5 PLM 앙상블
   │
   │ (Q3 best Per-emotion-Weighted, F1=0.861)
   ▼
Triple-Builder (auto_tagged_to_triples.py)
   │
   │ Turtle 직렬화
   ▼
HTTP POST http://localhost:3030/moodia/data?default
   │
   ▼
Apache Jena Fuseki ──▶ KG 적재 + 인덱싱
                     ──▶ 검색·탐색 루프(UC3·UC6)에 반영

(3차 산출: 365 LyricSentence × hasMood × hasLyricsTheme = 2,193 트리플)
```

---

## 3. 컴포넌트 책임 분리 (4인 + KG)

| 컴포넌트 | 담당 | 역할 |
|---|---|---|
| Flutter 앱 | C 에이전트 | UI, JWT 저장, 그래프 시각화 |
| FastAPI | D 에이전트 | 인증 / 검색 / 캐시 / SPARQL 래핑 |
| Apache Jena Fuseki | A 에이전트 | T-Box(스키마) + A-Box(인스턴스) 저장·서빙 |
| ML 모델 | B 에이전트 | 가사 → 감정·주제 자동 태깅 |
| Redis | D 에이전트 | 검색·자동완성 캐시 (TTL 5분) |
| PostgreSQL | D 에이전트 | 사용자·즐겨찾기·플레이리스트 (4차 P1) |

---

## 4. 외부 인터페이스 합의

| 인터페이스 | 합의 문서 | 단일 책임자 |
|---|---|---|
| C ↔ D (REST API) | `D_backend-agent/api/openapi.md` | D |
| D ↔ A (SPARQL) | `A_kg-agent/triplestore/endpoint_spec.md` | A |
| B → A (자동 태깅 트리플) | `A_kg-agent/ontology/auto_tagged_v0.ttl` 형식 | A |
| URI / prefix 정책 | `A_kg-agent/ontology/prefixes.md` | A |
| Mood ↔ B 라벨 매핑 | (4차 D2 합의 예정) | A + B |

---

## 5. 비기능 요구사항 ↔ 라이브 측정값

| 항목 | 요구사항 | 라이브 측정 | 결과 |
|---|---:|---:|:--:|
| 검색 응답 95pct | ≤ 1.5 s | **48.5 ms** | ✅ 30× |
| 자동완성 응답 | ≤ 300 ms | (4차 측정) | ⏳ |
| 3-hop 그래프 | ≤ 3 s | (4차 측정) | ⏳ |
| Redis TTL | 5분 | placeholder | 🔄 4차 |
| JWT Access | 15분 | ✅ | ✅ |
| JWT Refresh | 7일 | ✅ | ✅ |
| bcrypt cost | ≥ 12 | 12 | ✅ |
| 가용성 | ≥ 99.5% | (현재 dev) | ⏳ 운영 후 측정 |

---

## 6. 데이터 모델 (4-tier 데이터 위치)

| 데이터 | 위치 | 형식 | 갱신 주체 |
|---|---|---|---|
| Song / Artist / Album / Genre / Mood / LyricsTheme / Era / Person / Agency / Place | Fuseki | RDF Turtle | A (수동) + B (자동) |
| LyricSentence (자동 태깅 결과) | Fuseki | RDF Turtle | B → A 인계 |
| 사용자 계정·비밀번호 hash | PostgreSQL | SQL row | D (인증) |
| 즐겨찾기·플레이리스트·플레이리스트-곡 | PostgreSQL | SQL row | D |
| 검색·자동완성 캐시 | Redis | JSON (TTL 300s) | D |
| JWT Access·Refresh | Flutter SecureStorage | Encrypted | C |

---

## 7. 환경 사양 (라이브 기준)

| 컴포넌트 | 버전·사양 |
|---|---|
| Apache Jena Fuseki | 5.4.0 (in-memory `--mem --update /moodia`, 4차에 TDB2 전환) |
| FastAPI | 0.110+ (uvicorn) |
| Python | 3.11 (conda env `sw_eng`) |
| Flutter SDK | 3.41.9 stable |
| Android SDK | 36.0.0 + cmdline-tools |
| Redis | 7.x (4차 실연결) |
| PostgreSQL | 16 (4차 마이그레이션) |
| GPU (B용) | NVIDIA RTX A6000 49 GB |
| OS | Linux 6.8.0-60-generic |
| 디스크 잔여 | 5.9 GB (관리 중) |

---

## 8. 보안 모델

| 자원 | 인증 | 권한 |
|---|---|---|
| /v1/auth/signup, login, refresh | 불필요 | Guest |
| /v1/search, autocomplete, explore, songs(GET) | Bearer JWT Access | Member |
| /v1/playlists(*), /v1/favorites(*) | Bearer JWT Access | Member (자기 자원만) |
| /v1/songs (POST) | Bearer JWT Access + role=admin | Admin |
| Fuseki SPARQL Update | (운영) Service Token / (개발) 무인증 | D 백엔드만 호출 |
| 비밀번호 | bcrypt cost 12 hash | DB 저장 |
| 5회 실패 잠금 | Redis counter, 10분 | UC2 |

---

## 9. 4차 스프린트에서 추가될 컴포넌트

```
[추가 1] LLM → SPARQL 변환 (D + A)
   /v1/nl_search?q="60년대 록 슬픈 곡"
       └─▶ LLM (OpenAI / 로컬) → 프롬프트 템플릿
       └─▶ SPARQL Q3로 자동 변환
       └─▶ Fuseki 호출 → 응답

[추가 2] SHACL 제약 (A)
   pyshacl 또는 Jena SHACL 유효성 검증
   ms:bpm xsd:integer ≥ 0
   ms:releasedDate xsd:date 형식
   ms:Song hasMood ms:Mood (1..1) 등 10종

[추가 3] TDB2 영구 모드 (A)
   in-memory → 디스크 영구 저장
   백업/복원 스크립트

[추가 4] 멜론 실데이터 ETL (A + B)
   2019~2023 메타데이터 ≥ 100곡 적재
   가상 그래프와 분리된 named graph 사용 검토
```
