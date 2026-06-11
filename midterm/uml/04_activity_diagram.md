# UML — 활동 다이어그램 (Activity Diagram)

> **대상**: Moodia 핵심 워크플로의 절차적 흐름 (분기·병행·동기화 포함)
> **표기**: 텍스트(ASCII) — `( )` 시작/종료, `[ ]` 액션, `< >` 결정, `=` 동기화 막대, `||` 병행
> **출처**: `D_backend-agent/api/openapi.md`, `B_ml-kg-support-agent/completed/*.md`, `A_kg-agent/triplestore/sample_queries_v2.sparql`

---

## AD-1. 키워드·필터 검색 (UC3) — 캐시·SPARQL 분기

```
                  ( 시작 )
                     │
                     ▼
        [ 사용자: 검색어 + 필터 입력 ]
                     │
                     ▼
        [ Flutter: 300ms debounce 적용 ]
                     │
                     ▼
        [ Flutter: AuthInterceptor → Bearer 첨부 ]
                     │
                     ▼
        [ FastAPI: GET /v1/search 수신 ]
                     │
                     ▼
        < JWT 유효? >─── No ──▶ [ 401 Unauthorized ] ─▶ ( 종료 )
                     │ Yes
                     ▼
        [ cache_key = "search:{q}:{filters}" 생성 ]
                     │
                     ▼
        < Redis 캐시 hit? >─── Yes ──▶ [ 캐시 JSON 반환 ]
                     │ No                          │
                     ▼                             │
        [ sanitize_uri_local_name() ]              │
        [ SPARQL Q3 빌드 (hasGenre + CONTAINS) ]   │
                     │                             │
                     ▼                             │
        [ SparqlClient.query() ]                   │
        [ Fuseki ARQ 실행 ]                         │
                     │                             │
                     ▼                             │
        < bindings 비어있음? >─ Yes ─▶ [ 200 {songs:[], total:0} ]
                     │ No                          │
                     ▼                             │
        [ JSON → SearchResult 변환 ]               │
        [ Redis SET (TTL 300s) ]                   │
                     │                             │
                     └────────────┬────────────────┘
                                  ▼
                  [ 200 {songs, nodes, edges, query_time_ms} ]
                                  │
                                  ▼
                  [ Flutter: 카드 리스트 + graphview 미리보기 ]
                                  │
                                  ▼
                              ( 종료 )
```

### 1.1 분기 조건 정리

| 결정 노드 | 분기 | 처리 |
|---|---|---|
| JWT 유효? | No | 401, refresh 토큰으로 재시도 (UC9) |
| Redis 캐시 hit? | Yes | ~5 ms 단축 경로 |
| bindings 비어있음? | Yes | total=0 응답, "결과 없음" UI |

---

## AD-2. ML 자동 감정·주제 태깅 → KG 적재 (UC13 + UC12)

```
        ( 시작 )
           │
           ▼
[ seed_eda_expanded.jsonl 또는 lyrics_sentence_emotion.jsonl 로드 ]
           │
           ▼
       =====║=====   (병행 fork)
       ║         ║
       ▼         ▼
[ 5 PLM 추론 ]  [ 룰 기반 ThemeClassifier ]
[ klue-roberta │  [ lyrics_theme_lexicon.json ]
  koelectra    │  [ 12 theme 매칭 ]
  kcbert       │
  klue-bert    │
  deberta-v3 ] │
       │         │
       ▼         │
[ Per-emo weighted soft voting ]
[ argmax → emotion + confidence ]
       ║         ║
       =====║=====   (join 동기화)
                │
                ▼
< confidence ≥ 0.5 ? >── No ──▶ [ skip / human_review 큐 ]
                │ Yes
                ▼
[ build_triples(sentence, emotion, theme, conf) ]
[ Turtle 직렬화 → auto_tagged_v0.ttl ]
                │
                ▼
[ HTTP POST /moodia/data?default ]
[ Content-Type: text/turtle ]
                │
                ▼
< Fuseki 200 OK ? >── No ──▶ [ retry 3회, 실패 시 dead_letter.log ]
                │ Yes                                     │
                ▼                                         │
[ 검증 SPARQL: SELECT (COUNT(?s) AS ?n)                    │
              WHERE {?s a ms:LyricSentence} ]              │
                │                                          │
                ▼                                          │
< n = 기대값 ? >── No ─▶ [ 차이만큼 재적재 ]──────────────▶│
                │ Yes                                      │
                ▼                                          ▼
[ completed/2026-05-09_q1q2q3q4q5_execution.md 기록 ]   ( 비정상 종료 )
                │
                ▼
            ( 종료 )
```

### 2.1 산출 단계별 결과

| 단계 | 입력 | 출력 | 측정 |
|---|---|---|---|
| 5 PLM 추론 | sentence | logits 5세트 | ~50 ms/sent (GPU) |
| Soft voting | logits | emotion + conf | ~5 ms |
| Theme rule | sentence | theme | ~1 ms |
| Triple build | (s,e,t,c) | Turtle | ~1 ms |
| Fuseki INSERT | 2,193 트리플 | 200 OK | ~50 ms |
| COUNT verify | — | n=365 | ~5 ms |

---

## AD-3. 신규 사용자: 가입 → 로그인 → 검색 (E2E 사용자 여정)

```
        ( 앱 실행 )
           │
           ▼
        [ SplashScreen 2초 ]
           │
           ▼
        < secure_storage.access 존재? >── Yes ─▶ [ HomeScreen ] ─▶ AD-1
           │ No
           ▼
        [ LoginScreen ]
           │
           ▼
        < "가입" 버튼? >── Yes ─▶ [ SignupScreen ]
           │ No                       │
           │                          ▼
           │                  [ 이메일·비번·닉네임 입력 ]
           │                          │
           │                          ▼
           │                  [ POST /v1/auth/signup ]
           │                          │
           │                          ▼
           │                  < 409 이메일 중복? >── Yes ─▶ [ 에러 표시 ] ─┐
           │                          │ No                                │
           │                          ▼                                   │
           │                  [ bcrypt(12) hash ]                         │
           │                  [ users INSERT ]                            │
           │                          │                                   │
           │                          ▼                                   │
           │                  [ 201 Created ]                             │
           │                          │                                   │
           │◀─────────────────────────┘◀─────────────────────────────────┘
           ▼
        [ 이메일·비번 입력 ]
           │
           ▼
        [ POST /v1/auth/login ]
           │
           ▼
        < 5회 실패 잠금? >── Yes ─▶ [ 429 — 10분 대기 ] ─▶ ( 종료 )
           │ No
           ▼
        < bcrypt verify? >── No ─▶ [ Redis INCR fail_count ] ─┐
           │ Yes                                              │
           ▼                                                  │
        [ Access(15m) + Refresh(7d) 발급 ]                    │
        [ flutter_secure_storage.save() ]                     │
           │                                                  │
           ▼                                                  │
        [ HomeScreen ]                                        │
           │                                                  │
           ▼                                                  │
        AD-1 검색 진입ーー◀─────────────────────────────────  │
                                                             │
        (실패 시 LoginScreen 재표시)◀─────────────────────────┘
```

---

## AD-4. 그래프 N-hop 탐색 (UC6) — 재귀 활동

```
        ( 곡 카드 탭 )
              │
              ▼
        [ Flutter: SongDetailScreen ]
              │
              ▼
        [ GET /v1/songs/{id} → Q8 DESCRIBE ]
              │
              ▼
        [ graphview 위젯 초기화 (depth=0, root만) ]
              │
              ▼
       ┌──── ( 사용자 인터랙션 대기 ) ◀─────────┐
       │      │                                │
       │      ▼                                │
       │   < 노드 탭? >                         │
       │      │ Yes                            │
       │      ▼                                │
       │   < depth ≥ 3? >── Yes ─▶ [ "탐색 한계" 토스트 ]──┐
       │      │ No                             │           │
       │      ▼                                │           │
       │   [ GET /v1/explore/{node_id}?depth=1 ]│          │
       │      │                                │           │
       │      ▼                                │           │
       │   [ Q-C UNION SPARQL 실행 ]            │           │
       │      │                                │           │
       │      ▼                                │           │
       │   [ 응답 nodes/edges merge ]           │           │
       │   [ graphview 점진 확장 ]              │           │
       │      │                                │           │
       └──────┼────────────────────────────────┘           │
              │                                             │
              ▼                                             │
        < "닫기" 탭? >── Yes ─▶ ( 종료 ) ◀──────────────────┘
              │ No
              └─▶ (대기로 복귀)
```

---

## AD-5. Admin 곡 등록 (UC11) — 트랜잭션 활동

```
        ( Admin: 곡 등록 폼 제출 )
              │
              ▼
        [ POST /v1/songs (JWT role=admin) ]
              │
              ▼
        < role=admin? >── No ─▶ [ 403 Forbidden ] ─▶ ( 종료 )
              │ Yes
              ▼
        [ 입력 검증: title, artist, year ]
              │
              ▼
        =====║===== (병행)
        ║         ║
        ▼         ▼
[ SPARQL ASK    [ MusicBrainz API
  곡 중복 검사 ]  메타 보강 (선택) ]
        ║         ║
        =====║=====
              │
              ▼
        < 중복? >── Yes ─▶ [ 409 Conflict ] ─▶ ( 종료 )
              │ No
              ▼
        [ Turtle 빌드:
          msd:song_<uuid> a ms:Song ;
            ms:title "..." ;
            ms:performedBy msd:artist_<uri> ;
            ms:hasGenre msd:genre_... ]
              │
              ▼
        [ SPARQL UPDATE INSERT DATA { ... } ]
              │
              ▼
        < Fuseki 200 OK? >── No ─▶ [ 500 + rollback (없음) ] ─▶ ( 종료 )
              │ Yes
              ▼
        [ Redis: 관련 캐시 키 무효화 ]
        [ ("search:*" 패턴 DEL) ]
              │
              ▼
        [ 201 Created + song_id ]
              │
              ▼
        [ Admin UI 갱신 ]
              │
              ▼
            ( 종료 )
```

---

## 6. PlantUML 변환 예시 (참고)

```plantuml
@startuml AD-1-search
start
:사용자 검색어 + 필터 입력;
:Flutter 300ms debounce;
:GET /v1/search;
if (JWT 유효?) then (No)
  :401 Unauthorized;
  stop
endif
if (Redis cache hit?) then (Yes)
  :캐시 JSON 반환;
else (No)
  :SPARQL Q3 빌드 + 실행;
  :Redis SET (TTL 300s);
endif
:200 SearchResult;
:카드 리스트 렌더;
stop
@enduml
```
