# UML — 통신 다이어그램 (Communication Diagram)

> **대상**: Moodia 핵심 시나리오의 객체 간 메시지 교환 (시퀀스의 객체 중심 표현)
> **표기**: 텍스트(ASCII) — `[객체]` 노드, `─번호:이름()─▶` 메시지, `1.1`/`1.2` 중첩 호출
> **출처**: `03_sequence_diagram.md` (시간순 → 객체 중심 변환), `D_backend-agent/api/`, `B_ml-kg-support-agent/`

> 통신 다이어그램은 Sequence와 의미적으로 동등하지만, 시간 축이 아닌 **객체 토폴로지**를 강조합니다.
> 메시지 번호로 순서를 표현합니다 (예: `1.` → `1.1.` → `1.1.1.`).

---

## CD-1. 로그인 흐름 (= SD-1)

```
                            ┌──────────────┐
                            │ [User]       │
                            │ (Actor)      │
                            └──────┬───────┘
                                   │ 1: 로그인 입력(email, pw)
                                   ▼
                            ┌──────────────┐
                            │ [Flutter]    │
                            │ LoginScreen  │
                            └──────┬───────┘
                                   │ 1.1: POST /v1/auth/login
                                   ▼
       ┌─── 1.1.5: 200 ────┌──────────────┐──── 1.1.1: SELECT user ────▶ ┌──────────────┐
       │   {access,refresh}│ [FastAPI]    │ ◀── 1.1.2: user_row ──────── │ [PostgreSQL] │
       │                   │ AuthRouter   │                              │ users        │
       │                   └──┬───────┬───┘                              └──────────────┘
       │                       │       │
       │                       │       │ 1.1.3: verify(pw, hash)
       │                       │       ▼
       │                       │  ┌──────────────┐
       │                       │  │ [HashService]│
       │                       │  │ bcrypt c=12  │
       │                       │  └──────────────┘
       │                       │       ▲
       │                       │       │ 1.1.3.1: true/false
       │                       │       │
       │                       │ 1.1.4: create_access(uid)
       │                       │ 1.1.4': create_refresh(uid)
       │                       ▼
       │                  ┌──────────────┐
       │                  │ [JwtService] │
       │                  │ HS256        │
       │                  └──────────────┘
       │                       ▲
       │                       │ 1.1.4.1: access (15m)
       │                       │ 1.1.4'.1: refresh (7d)
       │                       │
       ▼
┌──────────────┐
│ [Flutter]    │── 1.2: saveTokens() ──▶ ┌──────────────────┐
│ LoginScreen  │                         │ [SecureStorage]  │
└──────┬───────┘                         │ flutter_secure_  │
       │                                 │   storage        │
       │ 1.3: navigate('/home')          └──────────────────┘
       ▼
┌──────────────┐
│ [HomeScreen] │
└──────────────┘
```

### 1.1 메시지 시퀀스 표

| # | 발신 → 수신 | 메시지 | 반환 |
|---|---|---|---|
| 1 | User → Flutter | 로그인 입력 | — |
| 1.1 | Flutter → FastAPI | POST /v1/auth/login | {tokens} |
| 1.1.1 | FastAPI → PostgreSQL | SELECT user WHERE email=? | user_row |
| 1.1.2 | PostgreSQL → FastAPI | user_row | — |
| 1.1.3 | FastAPI → HashService | verify(plain, hash) | bool |
| 1.1.4 | FastAPI → JwtService | create_access(uid) | access |
| 1.1.4' | FastAPI → JwtService | create_refresh(uid) | refresh |
| 1.1.5 | FastAPI → Flutter | 200 {access, refresh} | — |
| 1.2 | Flutter → SecureStorage | saveTokens(a, r) | OK |
| 1.3 | Flutter → HomeScreen | navigate | — |

### 1.2 실패 분기 (5회 잠금)

| # | 메시지 |
|---|---|
| 1.1.3.1' | HashService → FastAPI : false |
| 1.1.6 | FastAPI → Redis : INCR fail:{email} |
| 1.1.7 | if count ≥ 5 → SET lockout:{email} TTL=600 |
| 1.1.8 | FastAPI → Flutter : 429 Too Many Requests |

---

## CD-2. 키워드 검색 흐름 (= SD-2)

```
                ┌──────────────┐
                │ [User]       │
                └──────┬───────┘
                       │ 2: 검색어+필터 입력
                       ▼
                ┌──────────────────┐
                │ [Flutter]        │
                │ SearchScreen     │
                └──────┬───────────┘
                       │ 2.1: GET /v1/search?q=Dawn&genre=kpop
                       ▼
        ┌── 2.6: 200 ──┌──────────────────┐── 2.1.1: GET cache_key ──▶ ┌──────────────┐
        │ {SearchResult}│ [FastAPI]        │◀── 2.1.2: miss ─────────── │ [Redis]       │
        │              │ SearchRouter     │── 2.1.5: SET (TTL 300s) ──▶ │ search:Dawn:* │
        │              └──┬───────────┬───┘                              └──────────────┘
        │                  │           │
        │                  │           │ 2.1.3: query(sparql_q3)
        │                  │           ▼
        │                  │      ┌──────────────────┐
        │                  │      │ [SparqlClient]   │
        │                  │      │ httpx async      │
        │                  │      └──────┬───────────┘
        │                  │             │ 2.1.3.1: POST /moodia/sparql
        │                  │             │           (Accept: srj+json)
        │                  │             ▼
        │                  │      ┌──────────────────┐
        │                  │      │ [Fuseki]         │
        │                  │      │ Apache Jena ARQ  │
        │                  │      │ TDB2 store       │
        │                  │      └──────────────────┘
        │                  │             ▲
        │                  │             │ 2.1.3.2: bindings JSON
        │                  │             │
        │                  │ 2.1.4: SearchResult 변환
        │                  │     (songs, nodes, edges)
        │                  ▼
        │           ┌──────────────┐
        │           │ [Pydantic]   │
        │           │ schemas      │
        │           └──────────────┘
        │
        ▼
┌──────────────────┐
│ [Flutter]        │ 2.7: render 카드 + graphview
│ SearchScreen     │
└──────────────────┘
```

### 2.1 메시지 시퀀스 표

| # | 발신 → 수신 | 메시지 | 반환 |
|---|---|---|---|
| 2 | User → Flutter | 검색어+필터 | — |
| 2.1 | Flutter → FastAPI | GET /v1/search | SearchResult |
| 2.1.1 | FastAPI → Redis | GET search:Dawn:kpop | nil/value |
| 2.1.2 | Redis → FastAPI | miss | — |
| 2.1.3 | FastAPI → SparqlClient | query(Q3) | bindings |
| 2.1.3.1 | SparqlClient → Fuseki | POST /moodia/sparql | — |
| 2.1.3.2 | Fuseki → SparqlClient | JSON bindings | — |
| 2.1.4 | FastAPI → Pydantic | 변환 | SearchResult |
| 2.1.5 | FastAPI → Redis | SETEX 300 | OK |
| 2.6 | FastAPI → Flutter | 200 SearchResult | — |
| 2.7 | Flutter → User | 렌더 | — |

### 2.2 캐시 hit 단축 경로

```
2 ─▶ 2.1 ─▶ 2.1.1 ─▶ 2.1.2': hit (value)
                          ▼
                       2.6': 200 (직접 반환, ~5ms)
```

---

## CD-3. ML 자동 태깅 → KG 적재 (= SD-3)

```
        ┌────────────────────┐
        │ [PM/B-script]      │
        │ run_ensemble.py    │
        └─────────┬──────────┘
                  │ 3: predict(sentences)
                  ▼
        ┌────────────────────┐ 3.1: forward(batch)  ┌────────────────────┐
        │ [Q3-Ensemble]      │─────────────────────▶│ [5 PLM models]     │
        │ EnsembleAggregator │◀─────────────────────│ klue-roberta...    │
        └─────────┬──────────┘ 3.1.1: logits        └────────────────────┘
                  │ 3.2: weighted_soft_voting()
                  │ 3.3: argmax → emotion+conf
                  │
                  │ 3.4: classify_theme(sentences)
                  ▼
        ┌────────────────────┐ 3.4.1: rule_match()  ┌────────────────────┐
        │ [ThemeClassifier]  │─────────────────────▶│ [theme_lexicon.    │
        │                    │◀─────────────────────│  json]             │
        └─────────┬──────────┘ 3.4.2: theme         └────────────────────┘
                  │
                  │ 3.5: build_triples(s, e, t, conf)
                  ▼
        ┌────────────────────┐
        │ [Triple-Builder]   │
        │ auto_tagged_to_    │
        │   triples.py       │
        └─────────┬──────────┘
                  │ 3.5.1: Turtle 직렬화
                  │ 3.5.2: write auto_tagged_v0.ttl
                  ▼
        ┌────────────────────┐
        │ [Filesystem]       │
        │ A_kg-agent/        │
        │   ontology/        │
        └─────────┬──────────┘
                  │ 3.6: POST /moodia/data?default
                  │      Content-Type: text/turtle
                  ▼
        ┌────────────────────┐
        │ [Fuseki]           │
        │ Triplestore        │ 3.6.1: 적재 + 인덱스 갱신
        └─────────┬──────────┘
                  │ 3.6.2: 200 OK
                  │
                  │ 3.7: 검증 SPARQL: COUNT(?s)
                  ▼
        ┌────────────────────┐
        │ [Fuseki]           │
        └─────────┬──────────┘
                  │ 3.7.1: n=365
                  ▼
        ┌────────────────────┐
        │ [PM/B-script]      │
        │ → completed/*.md   │
        └────────────────────┘
```

### 3.1 메시지 시퀀스 표

| # | 발신 → 수신 | 메시지 | 반환 |
|---|---|---|---|
| 3 | PM-script → Q3-Ensemble | predict(sentences) | labeled[] |
| 3.1 | Q3-Ensemble → 5 PLM | forward(batch) | logits |
| 3.2 | Q3-Ensemble → 자기 | weighted_soft_voting | scores |
| 3.3 | Q3-Ensemble → 자기 | argmax | emotion + conf |
| 3.4 | PM-script → ThemeClassifier | classify_theme | theme[] |
| 3.4.1 | ThemeClassifier → lexicon | rule_match | theme |
| 3.5 | PM-script → Triple-Builder | build_triples | Turtle bytes |
| 3.5.2 | Triple-Builder → FS | write .ttl | OK |
| 3.6 | PM-script → Fuseki | POST /moodia/data | 200 OK |
| 3.7 | PM-script → Fuseki | COUNT verify | n=365 |

---

## CD-4. 그래프 N-hop 탐색 (= SD-5)

```
   ┌──────────┐
   │ [User]   │
   └──────┬───┘
          │ 4: 곡 카드 탭
          ▼
   ┌──────────────────┐
   │ [Flutter]        │ 4.1: GET /v1/songs/{id}
   │ SongDetailScreen │─────────────────────────▶ ┌──────────────────┐
   │                  │◀────────────────────────  │ [FastAPI]        │
   └──────┬───────────┘ 4.1.1: Song + 1-hop neigh │ SongsRouter +    │
          │                                       │ ExploreRouter    │
          │ 4.2: render graphview (depth=0)       └────────┬─────────┘
          │                                                │ 4.1.0.1: SPARQL Q8 DESCRIBE
          ▼                                                ▼
   ┌──────────────────┐                            ┌──────────────────┐
   │ [User]           │                            │ [Fuseki]         │
   └──────┬───────────┘                            └──────────────────┘
          │ 4.3: 인접 노드 탭 (재귀, depth=1)
          ▼
   ┌──────────────────┐
   │ [Flutter]        │ 4.4: GET /v1/explore/{neighbor}?depth=1
   │ graphview        │─────────────────────────▶ ┌──────────────────┐
   │                  │◀────────────────────────  │ [FastAPI]        │
   └──────┬───────────┘ 4.4.1: nodes/edges       │ ExploreRouter    │
          │                                       └────────┬─────────┘
          │ 4.5: merge & 점진 확장                          │ 4.4.0.1: SPARQL Q-C UNION
          ▼                                                ▼
   ┌──────────────────┐                            ┌──────────────────┐
   │ [User]           │                            │ [Fuseki]         │
   └──────────────────┘                            └──────────────────┘
```

---

## 5. CD vs SD 매핑

| CD | 대응 SD | UC | 강조점 |
|---|---|---|---|
| CD-1 로그인 | SD-1 | UC2 | 객체 토폴로지 (5 객체 협력) |
| CD-2 검색 | SD-2 | UC3 | Redis miss 분기, SparqlClient 위치 |
| CD-3 ML 태깅 | SD-3 | UC13+UC12 | 5 PLM, ThemeClassifier 협력 |
| CD-4 N-hop | SD-5 | UC6 | 재귀 호출 구조 |

---

## 6. PlantUML 변환 예시 (참고)

```plantuml
@startuml CD-2-search
object User
object "Flutter:SearchScreen" as F
object "FastAPI:SearchRouter" as A
object "Redis" as R
object "SparqlClient" as S
object "Fuseki" as K

User -> F : 2: 검색어 입력
F -> A : 2.1: GET /v1/search
A -> R : 2.1.1: GET cache_key
R -> A : 2.1.2: miss
A -> S : 2.1.3: query(Q3)
S -> K : 2.1.3.1: POST /sparql
K -> S : 2.1.3.2: bindings
S -> A : (return)
A -> R : 2.1.5: SETEX
A -> F : 2.6: 200 SearchResult
F -> User : 2.7: render
@enduml
```

---

## 7. 메시지 번호 규약

| 패턴 | 의미 |
|---|---|
| `n.` | 최상위 흐름의 n번째 메시지 |
| `n.m.` | n 메시지 처리 중 발생한 m번째 호출 |
| `n.m.k.` | n.m 처리 중 발생한 k번째 호출 |
| `n'` | n과 동시 또는 대안 분기 (예: 5회 실패 시) |
| `n.k.1` | k 메시지의 응답(반환) |
