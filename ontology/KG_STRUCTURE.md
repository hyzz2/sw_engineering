# Moodia 지식그래프 구조 명세서

> **작성일**: 2026-05-09
> **버전**: v2.0.0 (자동 태깅 + 한국 가요 인스턴스 v2 포함)
> **저장소**: Apache Jena Fuseki 5.4.0 (in-memory, port 3030)
> **현재 트리플 수**: **3,055** (라이브)
> **쿼리 언어**: SPARQL 1.1

---

## 1. 네임스페이스 (Prefix)

| Prefix | URI | 용도 |
|---|---|---|
| `ms:` | `http://music-search.org/ontology#` | 클래스·속성·관계 정의 |
| `msd:` | `http://music-search.org/data/` | 인스턴스 데이터 (곡·아티스트 등) |
| `rdf:`, `rdfs:`, `owl:`, `xsd:`, `skos:`, `dc:`, `dct:` | 표준 W3C/Dublin Core | 메타·표준 |

---

## 2. 클래스 계층 (11종)

### 2.1 v1 핵심 (7종)
| 클래스 | URI | 설명 | 주요 속성 |
|---|---|---|---|
| `Song` | `ms:Song` | 노래 트랙 | `ms:title`, `ms:bpm`, `ms:musicalKey`, `ms:releasedDate`, `ms:durationSeconds`, `ms:lyrics` |
| `Artist` | `ms:Artist` | 가수·그룹 | `ms:artistName`, `ms:artistNationality`, `ms:debutYear` |
| `Album` | `ms:Album` | 앨범 | `ms:albumTitle`, `ms:releasedDate` |
| `Genre` | `ms:Genre` | 음악 장르 (SKOS 계층 사용) | `rdfs:label`, `skos:prefLabel`, `skos:broader` |
| `Mood` | `ms:Mood` | 감정 분위기 (B 자동 태깅) | `rdfs:label@ko/en` |
| `LyricsTheme` | `ms:LyricsTheme` | 가사 주제 (룰베이스 분류) | `rdfs:label@ko/en` |
| `Era` | `ms:Era` | 시대 분류 | `ms:eraStartYear`, `ms:eraEndYear` |

### 2.2 v2 NER 신규 (4종) — 국립국어원 NE 태그 매핑
| 클래스 | URI | NER 매핑 | 용도 |
|---|---|---|---|
| `Person` | `ms:Person` | PS_NAME | 작곡가·작사가·프로듀서 (`ms:Artist`의 슈퍼클래스) |
| `Agency` | `ms:Agency` | OG_NAME | 소속사·레이블·스튜디오 |
| `Place` | `ms:Place` | LC_OTHERS | 가사 속 지명·콘서트 장소 |
| `Event` | `ms:Event` | EV_OTHERS | 가사 속 사건·축제 (P3, 후속) |

### 2.3 자동 태깅 신규 (1종)
| 클래스 | URI | 용도 |
|---|---|---|
| `LyricSentence` | `ms:LyricSentence` | 문장 단위 가사 + 자동 태깅된 Mood/Theme (B → A 인계 결과) |

---

## 3. 관계 (ObjectProperty)

### 3.1 v1 핵심 (R01~R08)
| ID | 관계 | Domain → Range | 우선순위 |
|---|---|---|---|
| R01 | `ms:performedBy` | Song → Artist | P1 (Must) |
| R02 | `ms:inAlbum` | Song → Album | P1 |
| R03 | `ms:hasGenre` | Song/Artist → Genre | P1 |
| R04 | `ms:similarTo` | Song ↔ Song (Symmetric) | P2 (Should) |
| R05 | `ms:influencedBy` | Artist → Artist | P2 |
| R06 | `ms:hasMood` | Song/LyricSentence → Mood | P2 |
| R07 | `ms:featuredIn` | Artist → Song | P2 |
| R08 | `ms:composedBy` | Song → Person/Artist | P3 (Nice) |

### 3.2 v1.1 누락 보완
| 관계 | Domain → Range |
|---|---|
| `ms:hasLyricsTheme` | Song/LyricSentence → LyricsTheme |
| `ms:hasEra` | Song → Era |

### 3.3 v2 NER 신규
| 관계 | Domain → Range |
|---|---|
| `ms:wroteLyricsBy` | Song → Person |
| `ms:producedBy` | Song → Person |
| `ms:signedWith` | Artist → Agency |
| `ms:mentionsPlace` | Song → Place |
| `ms:mentionsEvent` | Song → Event |

### 3.4 자동 태깅 메타
| 관계 | 용도 |
|---|---|
| `ms:taggingConfidence` | LyricSentence → xsd:float (모델 신뢰도) |
| `ms:taggedBy` | LyricSentence → ms:TaggingMethod |

---

## 4. 데이터 속성 (DatatypeProperty)

```turtle
ms:title             rdfs:domain ms:Song    ; rdfs:range xsd:string .
ms:bpm               rdfs:domain ms:Song    ; rdfs:range xsd:integer .
ms:musicalKey        rdfs:domain ms:Song    ; rdfs:range xsd:string .
ms:durationSeconds   rdfs:domain ms:Song    ; rdfs:range xsd:integer .
ms:releasedDate      rdfs:domain ms:Song    ; rdfs:range xsd:date .
ms:lyrics            rdfs:domain ms:Song    ; rdfs:range xsd:string .
ms:artistName        rdfs:domain ms:Artist  ; rdfs:range xsd:string .
ms:artistNationality rdfs:domain ms:Artist  ; rdfs:range xsd:string .
ms:debutYear         rdfs:domain ms:Artist  ; rdfs:range xsd:integer .
ms:albumTitle        rdfs:domain ms:Album   ; rdfs:range xsd:string .
ms:eraStartYear      rdfs:domain ms:Era     ; rdfs:range xsd:integer .
ms:eraEndYear        rdfs:domain ms:Era     ; rdfs:range xsd:integer .
ms:taggingConfidence rdfs:range xsd:float .
```

---

## 5. SKOS 활용 — 장르 계층

```turtle
ms:Genre rdf:type owl:Class .

msd:genre_kpop        a ms:Genre ; skos:prefLabel "K-Pop"@en .
msd:genre_kpop_idol   a ms:Genre ; skos:broader msd:genre_kpop .
msd:genre_kpop_hiphop a ms:Genre ; skos:broader msd:genre_kpop .
msd:genre_dance       a ms:Genre ; skos:broader msd:genre_kpop .
msd:genre_ballad      a ms:Genre ; skos:prefLabel "Ballad"@en .
msd:genre_indie       a ms:Genre ; skos:prefLabel "Indie"@en .
msd:genre_rnb         a ms:Genre ; skos:prefLabel "R&B"@en .
```

---

## 6. 인스턴스 데이터 (3,055 트리플 — 라이브)

| 분류 | 적재 트리플 | 출처 |
|---|---:|---|
| `moodia_v1.ttl` (스키마 v1) | 253 | A 에이전트 |
| `sample_data_v0.ttl` (5곡 v0) | 161 | A 에이전트 |
| `moodia_v2.ttl` (스키마 v2 NER) | 348 | A 에이전트 |
| `sample_data_v1.ttl` (Person/Agency/Place v1) | 211 | A 에이전트 |
| `auto_tagged_v0.ttl` (365 LyricSentence) | 2,193 | B → A 자동 태깅 |
| `sample_data_v2_korean.ttl` (15곡 한국 가요) | 409 | A 에이전트 (가상 데이터) |
| **중복 제거 후 합계** | **3,055** | |

### 6.1 인스턴스 통계 (라이브 SPARQL)
```
Song          : 15
Artist        : 5  (LunaQ, NovaK, EchoG, HwaB, RioP)
Album         : 11 (Skylight, Starlit, Echoes of 90s, Neon City, Spring Letter, Blue Hour, Dream Walk, First Winter, ...)
Genre         : 7  (kpop, kpop_idol, kpop_hiphop, ballad, indie, rnb, dance)
Mood          : 6  (분노/슬픔/불안/상처/당황/기쁨)
LyricsTheme   : 12 (사랑/이별/꿈/자연/계절/일상/추억/자유/위로/저항/청춘/그리움)
Era           : 3  (1990s, 2010s, 2020s)
Person        : 3  (작곡가/작사가/프로듀서)
Agency        : 3  (가상 소속사 3종)
Place         : 3  (서울/한강/부산)
LyricSentence : 365 (자동 태깅 결과)
```

---

## 7. ER 다이어그램 (텍스트)

```
                                     ┌──────────────┐
                                     │  Agency      │
                                     │  (소속사)    │
                                     └──────▲───────┘
                                            │ signedWith
                       ┌──────────────┐     │       ┌──────────────┐
                       │   Era        │     │       │   Person     │
                       │  (시대)      │     │       │ (작곡/작사)  │
                       └──────▲───────┘     │       └──────▲───────┘
                              │ hasEra      │              │ composedBy / wroteLyricsBy
                              │             │              │
                  ┌───────────┴────┐   ┌────┴──────┐       │
                  │     Song       │◀──┤  Artist   │───────┘
                  │ (곡)           │   │ (가수)    │
                  └─┬──┬──┬──┬──┬──┘   └──▲────┬───┘
                    │  │  │  │  │         │    │ influencedBy
   performedBy ─────┘  │  │  │  │         │    │ (Artist→Artist)
   inAlbum ────────────┤  │  │  │         │    │
                       │  │  │  │         │    └────┘
                       ▼  │  │  │         │
                  ┌────────┴──┐│  │         │ featuredIn (Artist→Song)
                  │   Album   ││  │         │
                  └───────────┘│  │         │
                               │  │         │
        hasGenre ──────────────┘  │         │
        ┌───────────┐              │         │
        │   Genre   │ skos:broader │         │
        │ (장르)    │◀─────────────┘         │
        └───────────┘                        │
                                             │
        hasMood ─────────────────────────────┤
        ┌───────────┐                        │
        │   Mood    │                        │
        │ (감정)    │                        │
        └───────────┘                        │
                                             │
        hasLyricsTheme ──────────────────────┤
        ┌──────────────┐                     │
        │ LyricsTheme  │                     │
        │ (주제)       │                     │
        └──────────────┘                     │
                                             │
        mentionsPlace ───────────────────────┤
        ┌───────────┐                        │
        │  Place    │                        │
        └───────────┘                        │
                                             │
        similarTo (Symmetric: Song ↔ Song) ──┘

       ┌──────────────────┐
       │  LyricSentence   │  ← B 자동 태깅 결과 (365건)
       │ (가사 문장)      │
       └─┬─────┬──────────┘
         │     │ hasMood (B 모델)
         │     │ hasLyricsTheme (룰베이스 분류기)
         │     │
         ▼     ▼
       (Mood, LyricsTheme)
```

---

## 8. 핵심 SPARQL 쿼리 패턴

### Q-A. 키워드 검색 (D 백엔드 `/v1/search`)
```sparql
PREFIX ms:  <http://music-search.org/ontology#>
PREFIX rdfs:<http://www.w3.org/2000/01/rdf-schema#>

SELECT DISTINCT ?song ?title ?songLabel ?artistName ?albumName ?genreName ?moodLabel
WHERE {
  ?song a ms:Song ;
        ms:title ?title .
  OPTIONAL { ?song rdfs:label ?songLabel }
  OPTIONAL { ?song ms:performedBy ?a . ?a ms:artistName ?artistName }
  OPTIONAL { ?song ms:inAlbum ?al . ?al ms:albumTitle ?albumName }
  OPTIONAL { ?song ms:hasGenre ?g . ?g rdfs:label ?genreName . FILTER(LANG(?genreName) = "ko") }
  OPTIONAL { ?song ms:hasMood ?m . ?m rdfs:label ?moodLabel . FILTER(LANG(?moodLabel) = "ko") }
  FILTER(CONTAINS(LCASE(STR(?songLabel)), LCASE("꿈"))
      || CONTAINS(LCASE(STR(?title)), LCASE("dream")))
}
LIMIT 20
```

### Q-B. 자동완성 (D 백엔드 `/v1/autocomplete` ≤300ms 목표)
```sparql
SELECT DISTINCT ?node ?label ?type
WHERE {
  VALUES ?type { ms:Song ms:Artist ms:Album ms:Genre }
  ?node a ?type ; rdfs:label ?label .
  FILTER(STRSTARTS(LCASE(STR(?label)), LCASE("Da")))
}
LIMIT 10
```

### Q-C. 1-hop 그래프 탐색 (D 백엔드 `/v1/explore`)
```sparql
SELECT DISTINCT ?startNode ?rel ?neighbor
WHERE {
  VALUES ?startNode { <http://music-search.org/data/song_dawn_chaser> }
  ?startNode ?rel ?neighbor .
  FILTER(isIRI(?neighbor))
}
LIMIT 200
```

### Q-D. 의미 검색 — 슬픈 발라드
```sparql
SELECT ?song ?title ?artistName WHERE {
  ?song a ms:Song ; ms:title ?title ;
        ms:hasMood msd:mood_sadness ;
        ms:hasGenre msd:genre_ballad ;
        ms:performedBy ?a .
  ?a ms:artistName ?artistName .
}
```

### Q-E. 영향 그래프 (2-hop)
```sparql
SELECT ?song ?title ?infName WHERE {
  msd:artist_NovaK ms:influencedBy ?inf .
  ?inf ms:artistName ?infName .
  ?song ms:performedBy ?inf ; ms:title ?title .
}
```

### Q-F. 자동 태깅 결과 분포
```sparql
SELECT ?theme (COUNT(?s) AS ?n) WHERE {
  ?s a ms:LyricSentence ; ms:hasLyricsTheme ?theme .
} GROUP BY ?theme ORDER BY DESC(?n)
```

---

## 9. 운영 사양

| 항목 | 값 |
|---|---|
| Triplestore | Apache Jena Fuseki 5.4.0 |
| 가동 모드 | `--mem --update /moodia` (in-memory, dev) |
| 영구 저장 (예정) | TDB2 (4차 스프린트) |
| HTTP Endpoints | `/moodia/sparql` (Query), `/moodia/data` (Graph Store), `/moodia/update` (Update) |
| 헬스체크 | `/$/ping` |
| 적재 방식 | HTTP POST (CORS 무관, D 백엔드 같은 호스트) |
| D 백엔드 ↔ A | `httpx.AsyncClient` + 파라미터 바인딩 (인젝션 방지) |
| 검색 응답 (라이브) | **18.25ms** (목표 1.5s 대비 80배 빠름) |

---

## 10. 향후 확장 (4차 스프린트+)

1. TDB2 영구 저장 모드 전환
2. SHACL 제약 추가 (스키마 검증 자동화)
3. KG Embedding (TransE/ComplEx) — 추천에 활용
4. 사용자 기여 트리플 (D02) — 검토 후 반영
5. MusicBrainz ETL 파이프라인 — 실제 곡 메타데이터 대량 수집
6. LyricsTheme BERTopic 자동 발견 — fallback 비율 ↓
