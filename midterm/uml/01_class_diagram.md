# UML — 클래스 다이어그램

> **대상**: Moodia 시스템의 도메인 모델 + 백엔드 라우터 + Flutter 화면 클래스
> **표기**: 텍스트(ASCII)로 표현, PlantUML/Mermaid 변환 가능
> **출처**: A `ontology/moodia_v2.ttl`, D `api/schemas/*.py`, C `lib/screens/*`, `lib/models/song.dart`

---

## 1. KG 도메인 클래스 (T-Box 기반)

```
                              ┌─────────────────────────┐
                              │       <<owl:Class>>     │
                              │         Person          │
                              │─────────────────────────│
                              │ + name : string         │
                              │ + personRole : string   │
                              └────────────▲────────────┘
                                           │ subClassOf
              ┌─────────────────────────┐  │
              │       Agency            │  │
              │─────────────────────────│  │
              │ + name : string         │  │
              │ + agencyType : string   │  │
              │ + agencyCountry : string│  │
              └─────────────────────────┘  │
                       ▲                   │
              signedWith                   │
                       │                   │
                       │      ┌────────────┴────────────┐
                       │      │        Artist           │
                       │      │─────────────────────────│
                       │      │ + name : string         │
                       │      │ + nationality : string  │
                       │      │ + debutYear : integer   │
                       └──────┤                         │
                              └──┬─┬─────┬──────────────┘
                                 │ │     │
                       performedBy │     │ influencedBy (self)
                                 ▼ │     │
                       ┌─────────────────┴───────────────────────┐
                       │                Song                     │
                       │─────────────────────────────────────────│
                       │ + title : string                        │
                       │ + lyric : string                        │
                       │ + bpm : integer                         │
                       │ + musicalKey : string                   │
                       │ + releasedDate : date                   │
                       │ + durationSeconds : integer             │
                       │ + rank : integer                        │
                       │ + year : integer                        │
                       │ + month : integer                       │
                       │ + likeCount : integer                   │
                       │ + isOST : boolean                       │
                       └─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─────────────────────┘
                         │ │ │ │ │ │ │ │ │ │
                  inAlbum│ │ │ │ │ │ │ │ │ │similarTo (Symmetric, self)
                         ▼ │ │ │ │ │ │ │ │ │
                  ┌─────────┴┐│ │ │ │ │ │ │ │
                  │ Album    ││ │ │ │ │ │ │ │
                  │──────────││ │ │ │ │ │ │ │
                  │+albumTitle││ │ │ │ │ │ │
                  │+released  ││ │ │ │ │ │ │
                  └──────────┘│ │ │ │ │ │ │ │
                              │ │ │ │ │ │ │ │
                       hasGenre│ │ │ │ │ │ │ │
                              ▼ │ │ │ │ │ │ │
                  ┌─────────────┴┐│ │ │ │ │ │
                  │   Genre      ││ │ │ │ │ │
                  │──────────────││ │ │ │ │ │
                  │ + skos:broader   skos:narrower (계층)
                  └──────────────┘│ │ │ │ │ │
                                  │ │ │ │ │ │
                          hasMood │ │ │ │ │ │
                                  ▼ │ │ │ │ │
                  ┌────────────────┴┐│ │ │ │ │
                  │     Mood        ││ │ │ │ │
                  │─────────────────││ │ │ │ │
                  │ 6 instances:    ││ │ │ │ │
                  │ joy/sadness/    ││ │ │ │ │
                  │ anger/anxiety/  ││ │ │ │ │
                  │ hurt/embarrass  ││ │ │ │ │
                  └─────────────────┘│ │ │ │ │
                                     │ │ │ │ │
                       hasLyricsTheme│ │ │ │ │
                                     ▼ │ │ │ │
                  ┌──────────────────┴─┐│ │ │ │
                  │   LyricsTheme      ││ │ │ │
                  │ 12 instances:      ││ │ │ │
                  │ love/breakup/dream/││ │ │ │
                  │ nature/youth/...   ││ │ │ │
                  └────────────────────┘│ │ │ │
                                        │ │ │ │
                                hasEra  │ │ │ │
                                        ▼ │ │ │
                  ┌─────────────────────┴─┐│ │ │
                  │       Era             ││ │ │
                  │ era_80s..era_2020s    ││ │ │
                  │ + eraStartYear        ││ │ │
                  │ + eraEndYear          ││ │ │
                  └───────────────────────┘│ │ │
                                           │ │ │
                          mentionsPlace   │ │ │
                                           ▼ │ │
                          ┌─────────────────┴─┐│
                          │     Place         ││
                          │ + placeType       ││
                          │ + placeCountry    ││
                          └───────────────────┘│
                                               │
                          mentionsEvent (P3)   │
                                               ▼
                          ┌────────────────────┐
                          │     Event          │
                          │ (P3 — 후속 적재)   │
                          └────────────────────┘

  composedBy / wroteLyricsBy / producedBy: Song → Person
  featuredIn: Artist → Song
  similarTo: Song ↔ Song (Symmetric)
  influencedBy: Artist → Artist
```

### 1.1 클래스 통계

| 종류 | 개수 | 핵심 |
|---|:--:|---|
| 클래스 | 11 | Song, Artist, Album, Genre, Mood, LyricsTheme, Era, Person, Agency, Place, Event |
| ObjectProperty | 15 | performedBy, inAlbum, hasGenre, similarTo, influencedBy, hasMood, featuredIn, composedBy, hasLyricsTheme, hasEra, wroteLyricsBy, producedBy, signedWith, mentionsPlace, mentionsEvent |
| DataProperty | 16 | title, lyric, bpm, musicalKey, releasedDate, durationSeconds, rank, year, month, likeCount, isOST, name, nationality, debutYear, albumTitle, eraStartYear, eraEndYear, ... |

---

## 2. 백엔드 라우터·스키마 (FastAPI)

```
┌──────────────────────────┐         ┌──────────────────────────┐
│     <<router>>           │         │     <<router>>           │
│     AuthRouter           │         │     SearchRouter         │
│──────────────────────────│         │──────────────────────────│
│ + signup(req)            │         │ + search(q, filters)     │
│ + login(req): TokenPair  │         │ + autocomplete(prefix)   │
│ + logout()               │         └────────────┬─────────────┘
│ + refresh(token)         │                      │ uses
└─────────────┬────────────┘                      │
              │ uses                              │
              ▼                                   ▼
┌──────────────────────────┐         ┌──────────────────────────┐
│      <<service>>         │         │      <<service>>         │
│      JwtService          │         │      SparqlClient        │
│──────────────────────────│         │──────────────────────────│
│ + create_access(user_id) │         │ + query(sparql) : JSON   │
│ + create_refresh(user_id)│         │ + describe(uri) : Turtle │
│ + verify(token)          │         │ + autocomplete(prefix)   │
└──────────────────────────┘         │ + n_hop(uri, depth)      │
              ▲                       └────────────┬─────────────┘
              │                                    │ HTTP
┌─────────────┴────────────┐                       ▼
│     <<service>>          │         ┌──────────────────────────┐
│     HashService (bcrypt) │         │      Apache Jena Fuseki  │
│ cost = 12                │         │  /moodia/sparql          │
└──────────────────────────┘         │  /moodia/data            │
                                     │  /moodia/update          │
┌──────────────────────────┐         └──────────────────────────┘
│     <<router>>           │
│     ExploreRouter        │ — uses SparqlClient.n_hop
└──────────────────────────┘

┌──────────────────────────┐         ┌──────────────────────────┐
│     <<schema>>           │         │     <<schema>>           │
│     SignupRequest        │         │     SearchResult         │
│──────────────────────────│         │──────────────────────────│
│ + email : str            │         │ + songs : List[Song]     │
│ + password : str         │         │ + nodes : List[GraphNode]│
│ + nickname : str         │         │ + edges : List[GraphEdge]│
└──────────────────────────┘         │ + total : int            │
                                     │ + query_time_ms : float  │
┌──────────────────────────┐         └──────────────────────────┘
│     <<schema>>           │
│     TokenPair            │         ┌──────────────────────────┐
│──────────────────────────│         │     <<schema>>           │
│ + access_token : str     │         │     Song                 │
│ + refresh_token : str    │         │──────────────────────────│
│ + token_type : "bearer"  │         │ + song_id : UUID         │
└──────────────────────────┘         │ + title : str            │
                                     │ + artists : List[Artist] │
                                     │ + album : Album          │
                                     │ + genres : List[Genre]   │
                                     │ + mood : str             │
                                     └──────────────────────────┘
```

### 2.1 라우터 ↔ KG 클래스 매핑

| 라우터 | 호출 SPARQL | 사용 KG 클래스 |
|---|---|---|
| AuthRouter | (없음) | (PostgreSQL only) |
| SearchRouter | Q1, Q3, Q4, Q5 | Song, Artist, Album, Genre, Mood |
| ExploreRouter | Q6 (DESCRIBE), Q-C 1-hop | 모든 클래스 |
| SongsRouter | Q8 DESCRIBE | Song |
| PlaylistsRouter | (없음 — PostgreSQL) | — |

---

## 3. Flutter 클래스 (C 프론트엔드)

```
┌──────────────────────────┐
│      <<screen>>          │
│       MoodiaApp          │
│──────────────────────────│
│ - _router : GoRouter     │
│ - _theme : ThemeData     │
└────────────┬─────────────┘
             │
             ▼ navigates
┌──────────────────────────┐
│   AppRouter (go_router)  │
│ /splash /login /home     │
│ /search /song/:id        │
│ /playlist /mypage        │
└────────────┬─────────────┘
             │
             ▼
┌──────────────────────────┐    ┌──────────────────────────┐
│    SplashScreen          │    │    LoginScreen           │
│ 2초 후 /login            │───▶│ + email, password input  │
└──────────────────────────┘    │ + onLogin → AuthService  │
                                └────────────┬─────────────┘
                                             │
                                             ▼
                                ┌──────────────────────────┐
                                │     HomeScreen           │
                                │  가로 스크롤 카드 리스트  │
                                └────────────┬─────────────┘
                                             │
                                             ▼
                                ┌──────────────────────────┐
                                │    SearchScreen          │
                                │ + debounce 300ms         │
                                │ + autocomplete dropdown  │
                                │ + result card list       │
                                └────────────┬─────────────┘
                                             │
                                             ▼
                                ┌──────────────────────────┐
                                │   SongDetailScreen       │
                                │ + Song meta + graphview  │
                                └──────────────────────────┘

┌──────────────────────────┐    ┌──────────────────────────┐
│    <<service>>           │    │    <<service>>           │
│    ApiClient (Dio)       │───▶│    AuthService           │
│ + AuthInterceptor        │    │ + saveTokens()           │
│ + GET /v1/search         │    │ + refreshAccess()        │
│ + GET /v1/autocomplete   │    │ + logout()               │
│ + GET /v1/explore/:id    │    │ - secureStorage          │
└──────────────────────────┘    └──────────────────────────┘

┌──────────────────────────┐
│    <<model>>             │
│    Song                  │
│──────────────────────────│
│ + songId : String        │
│ + title : String         │
│ + artists : List<Artist> │
│ + mood : String?         │
│ + fromJson(map)          │
│ + toJson() : Map         │
└──────────────────────────┘
```

---

## 4. 주요 연관 관계 정리

| 출발 | 관계 | 도착 | 다중도 |
|---|---|---|---|
| Song | performedBy | Artist | 1..* |
| Song | inAlbum | Album | 0..1 |
| Song | hasGenre | Genre | 0..* |
| Song | hasMood | Mood | 0..* |
| Song | hasLyricsTheme | LyricsTheme | 0..* |
| Song | hasEra | Era | 0..1 |
| Song | composedBy / wroteLyricsBy / producedBy | Person | 0..* |
| Song | mentionsPlace | Place | 0..* |
| Artist | signedWith | Agency | 0..1 |
| Artist | influencedBy | Artist | 0..* (self-association) |
| Song | similarTo | Song | 0..* (Symmetric) |
| LyricSentence | hasMood | Mood | 1..1 (B 자동 태깅) |
| LyricSentence | hasLyricsTheme | LyricsTheme | 1..1 |

---

## 5. PlantUML 변환 예시 (참고)

```plantuml
@startuml
class Song {
  +title : string
  +bpm : integer
  +releasedDate : date
}
class Artist {
  +name : string
  +debutYear : integer
}
class Person <<owl:Class>>
Artist --|> Person
Song --> Artist : performedBy 1..*
Song --> Album : inAlbum 0..1
Song --> Genre : hasGenre 0..*
Song --> Mood : hasMood 0..*
Song --> LyricsTheme : hasLyricsTheme 0..*
Song --> Era : hasEra 0..1
Song --> Person : composedBy 0..*
Song --> Place : mentionsPlace 0..*
Artist --> Agency : signedWith 0..1
Artist --> Artist : influencedBy 0..*
Song --> Song : similarTo 0..* <<symmetric>>
@enduml
```
