# UML — 순차 다이어그램 (Sequence Diagram)

> **대상**: Moodia의 핵심 3 유스케이스 시간순 흐름
> **표기**: 텍스트(ASCII) + 메시지 번호. PlantUML/Mermaid 변환 가능
> **출처**: `D_backend-agent/api/openapi.md`, `A_kg-agent/triplestore/sample_queries_v2.sparql`, `B_ml-kg-support-agent/completed/2026-05-09_q1q2q3q4q5_execution.md`

---

## SD-1. 로그인 (UC2)

```
 User      Flutter        FastAPI         BcryptHash      JwtService    PostgreSQL  SecureStorage
  │          │              │                │                │            │           │
  │ 1. 이메일·비밀번호 입력    │                │                │            │           │
  │─────────▶│              │                │                │            │           │
  │          │ 2. POST /v1/auth/login           │                │            │           │
  │          │              │                │                │            │           │
  │          │─────────────▶│                │                │            │           │
  │          │              │ 3. SELECT user WHERE email=?     │            │           │
  │          │              │─────────────────────────────────▶│            │           │
  │          │              │ 4. user_row (password_hash)      │            │           │
  │          │              │◀─────────────────────────────────│            │           │
  │          │              │ 5. verify(plain, hash)           │            │           │
  │          │              │───────────────▶│                │            │           │
  │          │              │ 6. true                        │            │           │
  │          │              │◀───────────────│                │            │           │
  │          │              │                                                │           │
  │          │              │ 7. create_access_token(uid)                    │           │
  │          │              │───────────────────────────────▶│              │           │
  │          │              │ 8. access (JWT, 15m)            │              │           │
  │          │              │◀───────────────────────────────│              │           │
  │          │              │ 9. create_refresh_token(uid)                   │           │
  │          │              │───────────────────────────────▶│              │           │
  │          │              │ 10. refresh (JWT, 7d)           │              │           │
  │          │              │◀───────────────────────────────│              │           │
  │          │              │                                                │           │
  │          │ 11. 200 { access_token, refresh_token, token_type:"bearer" }   │           │
  │          │◀─────────────│                                                │           │
  │          │ 12. saveTokens(access, refresh)                                │           │
  │          │──────────────────────────────────────────────────────────────────────────▶│
  │          │ 13. 홈 화면 라우팅                                                            │
  │◀─────────│                                                                            │
  │          │                                                                            │
  ┃ alt 5회 실패                                                                            │
  ┃    │     │              │ 6'. false (password mismatch)  │              │           │
  ┃    │     │              │                                                │           │
  ┃    │     │              │ Redis INCR fail_count          │              │           │
  ┃    │     │              │ if count >= 5: lockout 10min   │              │           │
  ┃    │     │ 11'. 429 Too Many Requests                                                  │
  ┃    │     │◀─────────────│                                                │           │
  ┃    │ 12'. "10분 후 재시도"                                                                │
  ┃    │◀────│                                                                            │
```

### 1.1 핵심 메시지

| # | 발신 → 수신 | 내용 |
|---|---|---|
| 1 | User → Flutter | 입력 |
| 2 | Flutter → FastAPI | POST /v1/auth/login |
| 3-4 | FastAPI → PostgreSQL | 사용자 조회 |
| 5-6 | FastAPI → BcryptHash | 비밀번호 검증 (cost=12) |
| 7-10 | FastAPI → JwtService | Access(15m) + Refresh(7d) 생성 |
| 11-13 | FastAPI → Flutter → SecureStorage | JWT 저장 후 홈 라우팅 |

### 1.2 비기능

- bcrypt cost = 12 (≈ 250 ms / 검증)
- JWT HS256 서명
- 5회 실패 → Redis 카운터 → 429 잠금 10분

---

## SD-2. 키워드·필터 검색 (UC3)

```
 User    Flutter    FastAPI    Redis     SparqlClient   Fuseki/SPARQL
  │        │          │         │            │              │
  │ 1. "Dawn" 입력 + 필터 (genre=kpop)         │            │              │
  │───────▶│          │         │            │              │
  │        │ 2. GET /v1/search?q=Dawn&genre=kpop                          │
  │        │          │         │            │              │
  │        │─────────▶│         │            │              │
  │        │          │ 3. cache_key("search:Dawn:kpop")                  │
  │        │          │────────▶│            │              │
  │        │          │ 4. miss │            │              │
  │        │          │◀────────│            │              │
  │        │          │                                                  │
  │        │          │ 5. build SPARQL Q3 with sanitize_uri_local_name() │
  │        │          │ 6. query(sparql)                                  │
  │        │          │────────────────────▶│                            │
  │        │          │                     │ 7. POST /moodia/sparql     │
  │        │          │                     │   (Accept: sparql-results+json) │
  │        │          │                     │───────────────▶│           │
  │        │          │                     │ 8. ARQ executes query      │
  │        │          │                     │     (Q3: hasGenre genre_kpop +  │
  │        │          │                     │      title CONTAINS "Dawn") │
  │        │          │                     │ 9. results JSON            │
  │        │          │                     │◀───────────────│           │
  │        │          │ 10. { bindings: [...] }                           │
  │        │          │◀────────────────────│                            │
  │        │          │                                                  │
  │        │          │ 11. transform → SearchResult { songs, nodes, edges }│
  │        │          │ 12. SET cache_key (TTL 300s)                      │
  │        │          │────────▶│                                         │
  │        │          │ 13. OK  │                                         │
  │        │          │◀────────│                                         │
  │        │          │                                                  │
  │        │ 14. 200 { songs:[Dawn Chaser], total:1, query_time_ms:48.5 }   │
  │        │◀─────────│                                                  │
  │        │ 15. 카드 리스트 렌더 (graphview 미리보기)                       │
  │◀───────│                                                              │

  ┃ 캐시 히트 시 (재검색):
  ┃    1~2 동일
  ┃    3 → 4'. hit
  ┃    14'. 200 (직접 응답, ~5ms)
```

### 2.1 핵심 측정값

| 단계 | 시간 |
|---|---:|
| Redis miss → SPARQL → 응답 | **48.5 ms** (라이브 측정) |
| Redis hit | < 5 ms (예상) |
| SPARQL 자체 실행 | ~10 ms |
| JSON 변환 + 네트워크 | ~33 ms |

> Product Backlog 비기능 N01 "검색 95pct ≤ 1.5 s" 대비 **30배 빠름**.

### 2.2 SPARQL 호출 (Q3 변형)

```sparql
SELECT DISTINCT ?song ?title ?artistName ?albumName ?genreName ?moodLabel
WHERE {
  ?song a ms:Song ; ms:title ?title .
  OPTIONAL { ?song ms:performedBy ?a . ?a ms:artistName ?artistName }
  OPTIONAL { ?song ms:inAlbum ?al . ?al ms:albumTitle ?albumName }
  ?song ms:hasGenre msd:genre_kpop_idol .
  OPTIONAL { ?song ms:hasMood ?m . ?m rdfs:label ?moodLabel . FILTER(LANG(?moodLabel)="ko") }
  FILTER(CONTAINS(LCASE(STR(?title)), "dawn"))
}
LIMIT 20
```

---

## SD-3. ML 자동 감정·주제 태깅 → KG 적재 (UC13 + UC12)

```
 PM/B-script   Q3-Ensemble   ThemeClassifier  Triple-Builder    Fuseki     A-KG-Agent
   │              │              │                │              │            │
   │ 1. seed_eda_expanded.jsonl (24,246 문장)        │              │            │
   │ — 또는 가사 sentence 365개                                                    │
   │              │              │                │              │            │
   │ 2. predict(sentences)        │                │              │            │
   │─────────────▶│              │                │              │            │
   │              │ 3. 5 PLM 추론  │                │              │            │
   │              │   (klue-roberta, koelectra, kcbert, klue-bert, deberta-v3) │
   │              │ 4. Per-emo weighted soft voting                              │
   │              │ 5. argmax → emotion_label + confidence                        │
   │ 6. labeled[][]                                                               │
   │◀─────────────│              │                │              │            │
   │ 7. classify_theme(sentences) │                │              │            │
   │─────────────────────────────▶│                │              │            │
   │              │              │ 8. lyrics_theme_lexicon.json 룰 매칭             │
   │              │              │ 9. theme_label (love/breakup/dream/...)       │
   │ 10. theme[]   │              │                │              │            │
   │◀─────────────────────────────│                │              │            │
   │ 11. build_triples(emotion+theme+confidence)                                  │
   │────────────────────────────────────────────▶│              │            │
   │              │              │                │              │            │
   │              │              │           ┌────┴────┐         │            │
   │              │              │ 12. for each (s, e, t):       │            │
   │              │              │   msd:sent_<id> a ms:LyricSentence ;       │
   │              │              │     ms:hasMood msd:mood_<e> ;              │
   │              │              │     ms:hasLyricsTheme msd:theme_<t> ;      │
   │              │              │     ms:taggingConfidence "0.87"^^xsd:float │
   │              │              │           └─────────┘         │            │
   │ 13. Turtle bytes (auto_tagged_v0.ttl, 2,193 트리플)                         │
   │◀────────────────────────────────────────────│              │            │
   │              │                                                            │
   │ 14. POST /moodia/data?default (Content-Type: text/turtle)                   │
   │────────────────────────────────────────────────────────────▶│            │
   │              │                                              │ 15. 적재 + │
   │              │                                              │  graph     │
   │              │                                              │  index     │
   │ 16. 200 OK   │                                              │            │
   │◀─────────────────────────────────────────────────────────────│            │
   │                                                              │            │
   │ 17. 검증 SPARQL: SELECT (COUNT(?s) AS ?n) WHERE {?s a ms:LyricSentence}     │
   │────────────────────────────────────────────────────────────▶│            │
   │ 18. n = 365  │                                              │            │
   │◀─────────────────────────────────────────────────────────────│            │
   │                                                              │            │
   │ 19. completed/2026-05-09_q1q2q3q4q5_execution.md 작성                       │
   │─────────────────────────────────────────────────────────────────────────▶│
   │                                                              │ 20. 인계  │
```

### 3.1 핵심 메시지

| # | 발신 → 수신 | 내용 |
|---|---|---|
| 1-6 | B 스크립트 → 5 PLM 앙상블 | 감정 라벨 + confidence |
| 7-10 | B → ThemeClassifier | LyricsTheme 룰 매칭 (lyrics_theme_lexicon.json) |
| 11-13 | B → Triple-Builder | Turtle 직렬화 (`auto_tagged_to_triples.py`) |
| 14-16 | B → Fuseki | HTTP POST `/moodia/data?default` |
| 17-18 | B → Fuseki | 검증 SPARQL (COUNT) |
| 19-20 | B → A | `completed/*.md` 인계 보고 |

### 3.2 핵심 측정값

| 단계 | 측정 |
|---|---|
| 5 PLM 추론 (단일 sentence) | ~50 ms (GPU RTX A6000) |
| Per-emo weighted ensemble | ~5 ms |
| Triple build (Python str concat) | ~1 ms |
| HTTP POST 2,193 트리플 | ~50 ms |
| Fuseki COUNT verify | ~5 ms |

### 3.3 산출물

- `B_ml-kg-support-agent/experiments/ensemble_results/summary.csv` — Q3 결과 (best F1 0.861)
- `A_kg-agent/ontology/auto_tagged_v0.ttl` — 365 LyricSentence 트리플 (2,193 트리플)
- `A_kg-agent/triplestore/auto_tagged_to_triples.py` — 변환 스크립트

---

## 4. PlantUML 변환 예시 (참고)

```plantuml
@startuml SD-2-search
actor User
participant "Flutter" as F
participant "FastAPI" as A
database "Redis" as R
participant "Fuseki" as K

User -> F: "Dawn" + genre=kpop
F -> A: GET /v1/search?q=Dawn&genre=kpop
A -> R: cache_key
R --> A: miss
A -> K: SPARQL Q3 (HTTP POST)
K --> A: bindings JSON
A -> R: SET (TTL 300s)
A --> F: 200 + {songs, nodes, edges, query_time_ms:48.5}
F --> User: 카드 리스트
@enduml
```

---

## 5. 추가 다이어그램 (간략)

### SD-4. 자동완성 (UC4) — 간이

```
User → Flutter: 키 입력 (예: "Da")
Flutter (300 ms debounce) → FastAPI: GET /v1/autocomplete?prefix=Da
FastAPI → Redis: cache hit?
  alt hit:  Redis → FastAPI → Flutter (~5 ms)
  alt miss: FastAPI → Fuseki: SPARQL Q-B (STRSTARTS)
            Fuseki → FastAPI → Redis SET → Flutter (~50 ms)
Flutter → User: 후보 ≤ 10
```

### SD-5. N-hop 그래프 탐색 (UC6)

```
User → Flutter: 곡 카드 탭
Flutter → FastAPI: GET /v1/explore/{node_id}?depth=1
FastAPI → Fuseki: SPARQL Q-C UNION (1-hop neighbors)
Fuseki → FastAPI → Flutter: nodes/edges JSON
Flutter (graphview): 노드·엣지 인터랙티브 그래프 렌더
User → Flutter: 인접 노드 탭
Flutter → FastAPI: GET /v1/explore/{neighbor}?depth=1   (재귀)
```
