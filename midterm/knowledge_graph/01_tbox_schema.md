# 지식그래프 — T-Box (스키마) 명세

> **대상**: Moodia KG OWL 2 + SKOS 온톨로지 v2.0.0
> **원본**: `A_kg-agent/ontology/moodia_v2.ttl`, `KG_STRUCTURE.md`, `CHANGELOG.md`
> **상태**: Apache Jena Fuseki에 라이브 적재 (`/moodia/sparql`)

---

## 1. 네임스페이스 (Prefix)

| Prefix | URI | 용도 |
|---|---|---|
| `ms:` | `<http://music-search.org/ontology#>` | 클래스·속성·관계 정의 |
| `msd:` | `<http://music-search.org/data/>` | 인스턴스 (곡·아티스트·앨범 등) |
| `owl:` | `<http://www.w3.org/2002/07/owl#>` | OWL 2 어휘 |
| `rdf:` | `<http://www.w3.org/1999/02/22-rdf-syntax-ns#>` | RDF 핵심 |
| `rdfs:` | `<http://www.w3.org/2000/01/rdf-schema#>` | label, comment, subClassOf |
| `xsd:` | `<http://www.w3.org/2001/XMLSchema#>` | string, integer, date, boolean |
| `skos:` | `<http://www.w3.org/2004/02/skos/core#>` | 장르 계층 (broader/narrower) |
| `dct:` | `<http://purl.org/dc/terms/>` | 메타 (created/modified/creator) |

**URI 명명 규칙** —
- 클래스: `ms:<PascalCase>` 예: `ms:Song`
- 속성: `ms:<camelCase>` 예: `ms:performedBy`
- 인스턴스: `msd:<type>_<slug>` 예: `msd:song_dawn_chaser`
- SKOS 장르: `msd:genre_<slug>` 예: `msd:genre_kpop_idol`

---

## 2. 클래스 (Class) — 11종

### 2.1 v1 핵심 7종

| ID | URI | 한국어 | 정의 |
|---|---|---|---|
| E01 | `ms:Song` | 노래 | 멜론 차트 등에서 수집된 개별 트랙 |
| E02 | `ms:Artist` | 아티스트 | 가수 또는 그룹 (v2: `subClassOf ms:Person`) |
| E03 | `ms:Album` | 앨범 | 노래가 수록된 앨범 |
| E04 | `ms:Genre` | 장르 | SKOS 계층 (broader/narrower) |
| E05 | `ms:Mood` | 분위기 | B 자동 태깅 (행복/슬픔 등 6종) |
| E06 | `ms:LyricsTheme` | 가사 주제 | B 룰 분류 (사랑/이별/꿈 등 12종) |
| E07 | `ms:Era` | 시대 | 80s/90s/2000s/2010s/2020s |

### 2.2 v2 NER 신규 4종 (국립국어원 NE 태그 매핑)

| ID | URI | NER 태그 | 용도 |
|---|---|---|---|
| E08 | `ms:Person` | PS_NAME | 작곡가·작사가·프로듀서 (`ms:Artist`의 슈퍼클래스) |
| E09 | `ms:Agency` | OG_NAME | 소속사·레이블·스튜디오 |
| E10 | `ms:Place` | LC_OTHERS | 가사 속 지명·콘서트 장소 |
| E11 | `ms:Event` | EV_OTHERS | 가사 속 사건·축제 (P3, 후속 적재) |

### 2.3 자동 태깅 신규 1종

| URI | 용도 |
|---|---|
| `ms:LyricSentence` | 문장 단위 가사 + 자동 태깅 결과 (B → A 인계, 365 인스턴스) |

### 2.4 클래스 계층

```
owl:Thing
   ├─ ms:Person
   │    └─ ms:Artist  (subClassOf ms:Person)
   ├─ ms:Song
   ├─ ms:Album
   ├─ ms:Genre  (skos:Concept)
   ├─ ms:Mood
   ├─ ms:LyricsTheme
   ├─ ms:Era
   ├─ ms:Agency
   ├─ ms:Place
   ├─ ms:Event
   └─ ms:LyricSentence
```

---

## 3. 객체 속성 (ObjectProperty) — 15종

### 3.1 v1 핵심 8종 (R01~R08)

| ID | URI | Domain → Range | 우선 | 특성 |
|---|---|---|:--:|---|
| R01 | `ms:performedBy` | Song → Artist | P1 | — |
| R02 | `ms:inAlbum` | Song → Album | P1 | — |
| R03 | `ms:hasGenre` | (Song/Artist) → Genre | P1 | domain 미선언 (의도) |
| R04 | `ms:similarTo` | Song ↔ Song | P2 | `owl:SymmetricProperty` |
| R05 | `ms:influencedBy` | Artist → Artist | P2 | — |
| R06 | `ms:hasMood` | Song → Mood | P2 | — |
| R07 | `ms:featuredIn` | Artist → Song | P2 | — |
| R08 | `ms:composedBy` | Song → Person | P3 | v2: range Artist→Person 확장 |

### 3.2 v1.1 누락 보완 2종

| ID | URI | Domain → Range | 우선 | 비고 |
|---|---|---|:--:|---|
| R09 | `ms:hasLyricsTheme` | Song → LyricsTheme | P2 | M01 수정 — E06 고립 해소 |
| R10 | `ms:hasEra` | Song → Era | P2 | M01 수정 — E07 고립 해소 |

### 3.3 v2 NER 기반 신규 5종

| ID | URI | Domain → Range | 우선 |
|---|---|---|:--:|
| R11 | `ms:wroteLyricsBy` | Song → Person | P2 |
| R12 | `ms:producedBy` | Song → Person | P2 |
| R13 | `ms:signedWith` | Artist → Agency | P2 |
| R14 | `ms:mentionsPlace` | Song → Place | P2 |
| R15 | `ms:mentionsEvent` | Song → Event | P3 |

---

## 4. 데이터 속성 (DatatypeProperty) — 16종

### 4.1 Song 속성

| URI | XSD 타입 | 설명 |
|---|---|---|
| `ms:title` | xsd:string | 곡 제목 |
| `ms:lyric` (또는 `ms:lyrics`) | xsd:string | 가사 본문 |
| `ms:bpm` | xsd:integer | BPM |
| `ms:musicalKey` | xsd:string | 조성 (예: "C major") |
| `ms:durationSeconds` | xsd:integer | 재생시간 (초) |
| `ms:releasedDate` | xsd:date | 발매일 ISO 8601 |
| `ms:rank` | xsd:integer | 멜론 차트 순위 |
| `ms:year` | xsd:integer | 차트 집계 연도 |
| `ms:month` | xsd:integer | 1~12 |
| `ms:likeCount` | xsd:integer | 누적 하트 수 |
| `ms:isOST` | xsd:boolean | OST 여부 |

### 4.2 Artist / Person / Agency / Place 속성

| URI | XSD 타입 | 도메인 |
|---|---|---|
| `ms:name` | xsd:string | (다중 도메인 — 의도) |
| `ms:nationality` | xsd:string | Artist |
| `ms:debutYear` | xsd:integer | Artist |
| `ms:albumTitle` | xsd:string | Album |
| `ms:eraStartYear` | xsd:integer | Era |
| `ms:eraEndYear` | xsd:integer | Era |
| `ms:personRole` | xsd:string | Person (composer/lyricist/producer) |
| `ms:agencyType` | xsd:string | Agency (entertainment/label/studio) |
| `ms:agencyCountry` | xsd:string | Agency |
| `ms:placeType` | xsd:string | Place (city/river/region) |
| `ms:placeCountry` | xsd:string | Place |

### 4.3 자동 태깅 메타

| URI | XSD 타입 | 도메인 |
|---|---|---|
| `ms:taggingConfidence` | xsd:float | LyricSentence |
| `ms:taggedBy` | (URI) | LyricSentence → ms:TaggingMethod |

---

## 5. SKOS 장르 계층

```
msd:genre_korean_popular        "한국 대중음악"
   ├─ msd:genre_kpop             "K-Pop / 케이팝"
   │     ├─ msd:genre_kpop_idol      "아이돌 팝"
   │     ├─ msd:genre_kpop_hiphop    "케이힙합"
   │     └─ msd:genre_dance          "댄스"
   ├─ msd:genre_ballad           "발라드"
   ├─ msd:genre_hiphop           "힙합"
   ├─ msd:genre_rnb              "R&B / 알앤비"
   ├─ msd:genre_rock             "록"
   ├─ msd:genre_indie            "인디"
   └─ msd:genre_trot             "트로트"
```

`skos:broader` / `skos:narrower` 양방향, `skos:prefLabel@ko` + `@en`.

---

## 6. Mood 인스턴스 (E05) — 6종

| URI | 한국어 | 영문 |
|---|---|---|
| `msd:mood_joy` (또는 `msd:mood_happy`) | 기쁨 | Joy / Happy |
| `msd:mood_sadness` (또는 `msd:mood_sad`) | 슬픔 | Sadness / Sad |
| `msd:mood_anger` | 분노 | Anger |
| `msd:mood_anxiety` | 불안 | Anxiety |
| `msd:mood_hurt` | 상처 | Hurt |
| `msd:mood_embarrassment` | 당황 | Embarrassment |

> B의 7-class 라벨에서 `중립`(label_code=99, 5건)을 제거한 6-class와 1:1 대응.

---

## 7. LyricsTheme 인스턴스 (E06) — 12종

| URI | 한국어 | 영문 |
|---|---|---|
| `msd:theme_love` | 사랑 | Love |
| `msd:theme_breakup` | 이별 | Breakup |
| `msd:theme_dream` | 꿈/희망 | Dream |
| `msd:theme_nature` | 자연 | Nature |
| `msd:theme_youth` | 청춘/파티 | Youth |
| `msd:theme_nostalgia` | 추억 | Nostalgia |
| `msd:theme_comfort` | 위로 | Comfort |
| `msd:theme_freedom` | 자유 | Freedom |
| `msd:theme_resistance` | 저항 | Resistance |
| `msd:theme_daily` | 일상 | Daily |
| `msd:theme_longing` | 그리움 | Longing |
| `msd:theme_season` | 계절 | Season |

---

## 8. Era 인스턴스 (E07) — 5종

| URI | 라벨 | 시작-종료 |
|---|---|---|
| `msd:era_80s` | 1980년대 | 1980-1989 |
| `msd:era_90s` | 1990년대 | 1990-1999 |
| `msd:era_2000s` | 2000년대 | 2000-2009 |
| `msd:era_2010s` | 2010년대 | 2010-2019 |
| `msd:era_2020s` | 2020년대 | 2020-2029 |

---

## 9. 통계 (라이브 적재 기준)

| 항목 | v1.0.0 | v2.0.0 (라이브) | 증가 |
|---|---:|---:|---:|
| 클래스 수 | 7 | **11** | +4 |
| ObjectProperty | 8 | **15** | +7 |
| DataProperty | 13 | **16** | +3 |
| SKOS 장르 | 8 | 8+ | (4차 세분화) |
| Mood 인스턴스 | 6 | 6 | — |
| LyricsTheme 인스턴스 | 0 (스키마만) | 12 | +12 |
| Era 인스턴스 | 5 | 5 | — |

---

## 10. 변경 이력 요약

| 버전 | 일자 | 핵심 |
|---|---|---|
| v1.0.0 | 2026-04-30 | 7 클래스 + 8 ObjectProperty + 9 DataProperty + SKOS 장르 |
| v1.1.0 | 2026-05-04 | M01 수정 — `ms:hasLyricsTheme`, `ms:hasEra` 추가 |
| v2.0.0 | 2026-05-04 | NER 4 신규 클래스 (Person/Agency/Place/Event) + 5 신규 ObjectProperty + H01·M02 수정 |

> 자세한 변경 내역: [`A_kg-agent/ontology/CHANGELOG.md`](../../A_kg-agent/ontology/CHANGELOG.md)
