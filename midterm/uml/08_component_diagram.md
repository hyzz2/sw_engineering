# UML — 컴포넌트 다이어그램 (Component Diagram)

> **대상**: Moodia 시스템의 소프트웨어 컴포넌트·인터페이스·의존성
> **표기**: 텍스트(ASCII) — `[컴포넌트]`, `( )` 제공/필요 인터페이스, `─O` 제공(lollipop), `─◯` 필요(socket)
> **출처**: `D_backend-agent/api/`, `A_kg-agent/triplestore/`, `B_ml-kg-support-agent/`, `C_frontend-agent/moodia_app/lib/`

---

## 1. 전체 컴포넌트 다이어그램

```
╔═══════════════════════════════════════════════════════════════════════════════════════╗
║                              Moodia System (sw_engineering/)                            ║
║                                                                                         ║
║  ┌──────────────────────────────┐                                                       ║
║  │  Frontend Subsystem (C)      │                                                       ║
║  │ ┌──────────────────────────┐ │                                                       ║
║  │ │ <<component>>            │ │                                                       ║
║  │ │   MoodiaApp              │ │                                                       ║
║  │ │ ─ go_router              │ │                                                       ║
║  │ │ ─ ThemeData              │ │                                                       ║
║  │ │   ─O IAppShell           │ │                                                       ║
║  │ └────┬─────────────────┬───┘ │                                                       ║
║  │      │ uses            │     │                                                       ║
║  │      ▼                 ▼     │                                                       ║
║  │ ┌────────┐    ┌─────────────┐│                                                       ║
║  │ │<<comp>>│    │<<component>>││                                                       ║
║  │ │Screens │    │ApiClient    ││                                                       ║
║  │ │(Splash,│    │ (Dio)       ││                                                       ║
║  │ │Login,  │    │ ─ AuthIntcp ││                                                       ║
║  │ │Home,   │    │ ─O IRestApi ││ ◯── 필요: ITokenStore, IRestBackend                   ║
║  │ │Search, │    └────┬────┬───┘│                                                       ║
║  │ │Detail) │         │    │    │                                                       ║
║  │ └────┬───┘         │    │    │                                                       ║
║  │      │ uses        │    │    │                                                       ║
║  │      ▼             ▼    │    │                                                       ║
║  │ ┌─────────────────────┐ │    │                                                       ║
║  │ │ <<component>>       │ │    │                                                       ║
║  │ │   AuthService       │ │    │                                                       ║
║  │ │  ─O ITokenStore     │ │    │                                                       ║
║  │ │  ─O IAuthFlow       │ │    │                                                       ║
║  │ └────────┬────────────┘ │    │                                                       ║
║  │          │ uses          │    │                                                      ║
║  │          ▼              │    │                                                       ║
║  │ ┌─────────────────────┐ │    │                                                       ║
║  │ │ <<component>>       │ │    │                                                       ║
║  │ │ flutter_secure_     │ │    │                                                       ║
║  │ │   storage           │ │    │                                                       ║
║  │ │  ─O ITokenStore     │ │    │                                                       ║
║  │ └─────────────────────┘ │    │                                                       ║
║  │                          │    │                                                      ║
║  │ ┌─────────────────────┐ │    │                                                       ║
║  │ │ <<component>>       │ │    │                                                       ║
║  │ │   GraphView         │ │    │                                                       ║
║  │ │ (3rd-party)         │ │    │                                                       ║
║  │ │  ─O IGraphRender    │ │    │                                                       ║
║  │ └─────────────────────┘ │    │                                                       ║
║  └──────────────────────────│────│───────────────────────────────────────────────────────║
║                             │    │ HTTPS :8000 / JWT Bearer                              ║
║                             ▼    ▼                                                       ║
║  ┌────────────────────────────────────────────────────────────────────────────────────┐ ║
║  │  Backend Subsystem (D)                                                              │ ║
║  │                                                                                    │ ║
║  │ ┌──────────────────────────────────────────────────────────────────────────────┐  │ ║
║  │ │ <<component>>  FastAPI App                                                    │  │ ║
║  │ │  ─O IRestBackend  (REST: /v1/auth, /v1/search, /v1/explore, /v1/songs, ...) │  │ ║
║  │ │                                                                                │  │ ║
║  │ │  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐               │  │ ║
║  │ │  │<<router>>  │  │<<router>>  │  │<<router>>  │  │<<router>>  │               │  │ ║
║  │ │  │AuthRouter  │  │SearchRouter│  │ExploreRtr  │  │SongsRouter │               │  │ ║
║  │ │  └────┬───────┘  └─────┬──────┘  └─────┬──────┘  └─────┬──────┘               │  │ ║
║  │ │       │  uses           │ uses          │ uses          │ uses                 │  │ ║
║  │ │       ▼                 ▼               ▼               ▼                       │  │ ║
║  │ │  ┌────────────┐  ┌────────────────┐  ┌──────────────────┐                       │  │ ║
║  │ │  │<<service>> │  │<<service>>     │  │<<service>>       │                       │  │ ║
║  │ │  │JwtService  │  │HashService     │  │SparqlClient      │                       │  │ ║
║  │ │  │ ─O IJwt    │  │ ─O IHash       │  │ ─O ISparql       │                       │  │ ║
║  │ │  │ ─◯ (PyJWT) │  │ ─◯ (bcrypt)    │  │ ─◯ ISparqlEndpt  │                       │  │ ║
║  │ │  └────────────┘  └────────────────┘  └────────┬─────────┘                       │  │ ║
║  │ │                                                │                                │  │ ║
║  │ │  ┌────────────────┐  ┌────────────────┐       │                                │  │ ║
║  │ │  │<<service>>     │  │<<service>>     │       │                                │  │ ║
║  │ │  │RedisCache      │  │PgRepository    │       │                                │  │ ║
║  │ │  │ ─O ICache      │  │ ─O IUserRepo   │       │                                │  │ ║
║  │ │  │ ─◯ IRedisProto │  │ ─O IPlaylist   │       │                                │  │ ║
║  │ │  └────────┬───────┘  └────────┬───────┘       │                                │  │ ║
║  │ └──────────│───────────────────│────────────────│────────────────────────────────┘  │ ║
║  └────────────│───────────────────│────────────────│──────────────────────────────────┘ ║
║               │ TCP :6379         │ TCP :5432       │ HTTP :3030 (SPARQL)                ║
║               ▼                   ▼                 ▼                                   ║
║  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────────────────────────────┐ ║
║  │ <<component>>   │  │ <<component>>   │  │  Knowledge Graph Subsystem (A)          │ ║
║  │ Redis           │  │ PostgreSQL      │  │ ┌─────────────────────────────────────┐ │ ║
║  │ ─O IRedisProto  │  │ ─O ISql         │  │ │ <<component>> Apache Jena Fuseki    │ │ ║
║  │  search:*       │  │  users          │  │ │  ─O ISparqlEndpoint                 │ │ ║
║  │  autocomplete:* │  │  playlists      │  │ │   /moodia/sparql  (Query)            │ │ ║
║  │  fail:<email>   │  │  favorites      │  │ │   /moodia/data    (Graph Store)      │ │ ║
║  │  TTL 300s       │  │                 │  │ │   /moodia/update  (SPARQL Update)    │ │ ║
║  └─────────────────┘  └─────────────────┘  │ └─────────────────────────────────────┘ │ ║
║                                            │ ┌─────────────────────────────────────┐ │ ║
║                                            │ │ <<artifact>> moodia_v2.ttl (T-Box)  │ │ ║
║                                            │ │ <<artifact>> auto_tagged_v0.ttl     │ │ ║
║                                            │ │ <<artifact>> TDB2 store              │ │ ║
║                                            │ └─────────────────────────────────────┘ │ ║
║                                            └─────────────────────────────────────────┘ ║
║                                                          ▲                              ║
║                                                          │ POST /moodia/data           ║
║  ┌──────────────────────────────────────────────────────│─────────────────────────────┐║
║  │  ML Subsystem (B)                                    │                              │║
║  │                                                      │                              │║
║  │ ┌──────────────────────┐  ┌──────────────────────┐  │ ┌──────────────────────┐    │║
║  │ │ <<component>>        │  │ <<component>>        │  │ │ <<component>>        │    │║
║  │ │ EnsembleClassifier   │  │ ThemeClassifier      │  │ │ TripleBuilder        │    │║
║  │ │ ─O IEmotionPredict   │  │ ─O IThemeClassify    │  │ │ ─O ITripleSerialize  │    │║
║  │ │ ─◯ I5PLM             │  │ ─◯ ILexicon          │  │ │ ─◯ IFusekiLoader     │────┘║
║  │ └──────────┬───────────┘  └──────────┬───────────┘  │ └──────────────────────┘     ║
║  │            │ ─◯                      │ ─◯           │                              ║
║  │ ┌──────────▼──────────┐  ┌───────────▼──────────┐   │                              ║
║  │ │ <<artifact>>        │  │ <<artifact>>         │   │                              ║
║  │ │ 5 PLM weights       │  │ lyrics_theme_        │   │                              ║
║  │ │ (HF cache)          │  │   lexicon.json       │   │                              ║
║  │ └─────────────────────┘  └──────────────────────┘   │                              ║
║  └──────────────────────────────────────────────────────│──────────────────────────────┘║
║                                                                                         ║
╚═════════════════════════════════════════════════════════════════════════════════════════╝
```

---

## 2. 컴포넌트 카탈로그

### 2.1 Frontend (C)

| 컴포넌트 | 위치 | 제공 인터페이스 | 필요 인터페이스 | 책임 |
|---|---|---|---|---|
| MoodiaApp | `lib/main.dart` | IAppShell | — | go_router 라우팅 root |
| Screens | `lib/screens/*.dart` | (UI) | IRestApi, ITokenStore | 화면 렌더 |
| ApiClient | `lib/services/api_client.dart` | IRestApi | IRestBackend (HTTP), ITokenStore | Dio + AuthInterceptor |
| AuthService | `lib/services/auth_service.dart` | IAuthFlow | ITokenStore, IRestApi | 토큰 lifecycle |
| flutter_secure_storage | (3rd-party) | ITokenStore | (OS keystore) | JWT 영속 저장 |
| GraphView | (3rd-party) | IGraphRender | — | 노드·엣지 인터랙티브 |

### 2.2 Backend (D)

| 컴포넌트 | 위치 | 제공 | 필요 | 책임 |
|---|---|---|---|---|
| FastAPI App | `api/main.py` | IRestBackend | (전체 서비스) | uvicorn ASGI app |
| AuthRouter | `api/routers/auth.py` | /v1/auth/* | IJwt, IHash, IUserRepo | 가입·로그인·refresh |
| SearchRouter | `api/routers/search.py` | /v1/search, /v1/autocomplete | ISparql, ICache | KG 키워드/자동완성 |
| ExploreRouter | `api/routers/explore.py` | /v1/explore | ISparql | N-hop 그래프 |
| SongsRouter | `api/routers/songs.py` | /v1/songs | ISparql | DESCRIBE + admin INSERT |
| JwtService | `api/services/jwt.py` | IJwt | (PyJWT) | HS256 access·refresh |
| HashService | `api/services/hash.py` | IHash | (bcrypt) | cost=12 |
| SparqlClient | `api/services/sparql.py` | ISparql | ISparqlEndpoint | httpx async wrapper |
| RedisCache | `api/services/cache.py` | ICache | IRedisProto | TTL·키 무효화 |
| PgRepository | `api/repositories/*.py` | IUserRepo, IPlaylist | ISql (asyncpg) | users/playlists/favorites |

### 2.3 Knowledge Graph (A)

| 컴포넌트 | 위치 | 제공 | 책임 |
|---|---|---|---|
| Apache Jena Fuseki | `triplestore/` (config) | ISparqlEndpoint | SPARQL 1.1 endpoint |
| moodia_v2.ttl | `ontology/` | (T-Box artifact) | 11 클래스, 15 ObjectProperty |
| auto_tagged_v0.ttl | `ontology/` | (A-Box artifact) | 365 LyricSentence 태깅 |

### 2.4 ML (B)

| 컴포넌트 | 위치 | 제공 | 필요 | 책임 |
|---|---|---|---|---|
| EnsembleClassifier | `experiments/q3_ensemble.py` | IEmotionPredict | I5PLM (HF) | Per-emo soft voting |
| ThemeClassifier | `theme/classifier.py` | IThemeClassify | ILexicon | 12 theme 룰 매칭 |
| TripleBuilder | `auto_tagged_to_triples.py` | ITripleSerialize | IFusekiLoader | Turtle 직렬화 + POST |

---

## 3. 인터페이스 명세 요약

| 인터페이스 | 메서드 (요약) | 제공자 | 사용자 |
|---|---|---|---|
| **IRestBackend** | GET/POST /v1/* | FastAPI App | ApiClient |
| **IRestApi** | search(), login(), explore(), ... | ApiClient | Screens |
| **ITokenStore** | save(), read(), wipe() | flutter_secure_storage | AuthService, ApiClient |
| **IAuthFlow** | login(), logout(), refresh() | AuthService | Screens |
| **IJwt** | create_access(), create_refresh(), verify() | JwtService | AuthRouter |
| **IHash** | hash(plain), verify(plain, h) | HashService | AuthRouter |
| **ISparql** | query(sparql), describe(uri), n_hop(uri, d) | SparqlClient | SearchRouter, ExploreRouter, SongsRouter |
| **ICache** | get(k), set(k, v, ttl), del_pattern(p) | RedisCache | SearchRouter |
| **IUserRepo** | find_by_email(), insert_user() | PgRepository | AuthRouter |
| **ISparqlEndpoint** | POST /sparql, POST /data, POST /update | Fuseki | SparqlClient, B-script |
| **IEmotionPredict** | predict(sentences) → labeled[] | EnsembleClassifier | B-script |
| **IThemeClassify** | classify(sentence) → theme | ThemeClassifier | B-script |
| **ITripleSerialize** | build(s, e, t, conf) → Turtle | TripleBuilder | B-script |

---

## 4. 의존성·계층 (Layered View)

```
┌──────────────────────────────────────────────────────┐
│  Layer 1 — Presentation (C 프론트엔드)                 │
│  Screens → ApiClient → AuthService                    │
└──────────────────────────┬───────────────────────────┘
                           │ HTTP/JWT
┌──────────────────────────▼───────────────────────────┐
│  Layer 2 — API (D FastAPI)                            │
│  Routers → Services (Jwt/Hash/Sparql/Cache/PgRepo)    │
└────────────┬──────────────┬──────────────┬───────────┘
             │              │              │
┌────────────▼─┐  ┌─────────▼────┐  ┌──────▼──────┐
│ Layer 3a:    │  │ Layer 3b:    │  │ Layer 3c:    │
│ Cache (Redis)│  │ User Store   │  │ KG (Fuseki)  │
│              │  │ (PostgreSQL) │  │              │
└──────────────┘  └──────────────┘  └──────▲──────┘
                                           │ POST /data
                            ┌──────────────┴───────────┐
                            │  Layer 4 — ML (B)        │
                            │  Ensemble → Theme →      │
                            │   TripleBuilder          │
                            └──────────────────────────┘
```

### 4.1 의존 방향 규칙

- ↑ 상위 계층은 하위 계층의 인터페이스만 알고, 구현체에 의존하지 않음 (DIP).
- L4 ML은 L3c KG에 단방향 적재 (B는 D 백엔드를 거치지 않음, AGENTS.md §4.3).
- L1 C는 L2 D만 호출, KG/DB에 직접 접근하지 않음 (계약: D OpenAPI).

---

## 5. 배포 단위 (Build Artifacts)

| 컴포넌트 | 빌드 산출물 | 패키지 매니저 |
|---|---|---|
| MoodiaApp + Screens + Services | `moodia_app.apk` / `.ipa` | `pub get` (Flutter) |
| FastAPI App + Routers + Services | uvicorn-launchable Python 패키지 | `pip` (`requirements.txt`) |
| EnsembleClassifier + ThemeClassifier | Python 모듈 (스크립트형) | `conda env sw_eng` |
| Fuseki | 4.10 zip + config | (수동 다운로드) |
| Redis | 7.x | apt / docker |
| PostgreSQL | 16 | apt / docker |

---

## 6. 컴포넌트 ↔ 다른 UML 매핑

| 컴포넌트 | 클래스 (01) | UC (02) | SD (03) | SM (05) |
|---|---|---|---|---|
| AuthRouter | AuthRouter | UC1, UC2, UC9, UC10 | SD-1 | SM-2, SM-3 |
| SearchRouter | SearchRouter | UC3, UC4 | SD-2, SD-4 | SM-4 |
| ExploreRouter | ExploreRouter | UC5, UC6 | SD-5 | — |
| SongsRouter | SongsRouter | UC11 | — | SM-1 |
| SparqlClient | SparqlClient | UC3, UC4, UC5, UC6, UC11 | SD-2, SD-3, SD-4, SD-5 | — |
| EnsembleClassifier | (Q3-Ensemble) | UC13 | SD-3 | SM-5 |
| ThemeClassifier | (ThemeClassifier) | UC13 | SD-3 | — |
| TripleBuilder | (Triple-Builder) | UC12, UC13 | SD-3 | SM-1 |

---

## 7. PlantUML 변환 예시 (참고)

```plantuml
@startuml component
package "Frontend (C)" {
  [MoodiaApp]
  [Screens]
  [ApiClient]
  [AuthService]
  () "ITokenStore" as TS
  [flutter_secure_storage] -up- TS
  [AuthService] --( TS
}

package "Backend (D)" {
  [FastAPI App]
  [AuthRouter]
  [SearchRouter]
  [SparqlClient]
  [RedisCache]
  () "IRestBackend" as REST
  [FastAPI App] -up- REST
  () "ISparql" as SP
  [SparqlClient] -up- SP
}

package "KG (A)" {
  [Fuseki]
  () "ISparqlEndpoint" as SE
  [Fuseki] -up- SE
}

package "ML (B)" {
  [EnsembleClassifier]
  [ThemeClassifier]
  [TripleBuilder]
}

[ApiClient] --( REST
[AuthRouter] ..> [SparqlClient]
[SearchRouter] ..> [SparqlClient]
[SparqlClient] --( SE
[TripleBuilder] --( SE : POST /moodia/data
@enduml
```

---

## 8. 미해결 사항 (4차 스프린트 이월)

| 컴포넌트 | 상태 | 비고 |
|---|---|---|
| `/v1/nl_search` (자연어 → SPARQL) | 미구현 | L01 백로그, 4차 예정 |
| FastAPI ↔ ML 비동기 인터페이스 | 미구현 | 현재는 사전계산 .ttl만 사용 |
| similarTo 자동 계산기 | 부분 구현 | embedding 기반 — 4차 |
| 운영 배포 (k8s) | 미설계 | `06_deployment_diagram.md` §6 참조 |
