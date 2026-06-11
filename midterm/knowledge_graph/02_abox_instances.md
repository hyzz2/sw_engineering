# 지식그래프 — A-Box (인스턴스) 매핑

> **대상**: Moodia KG에 적재된 실제 인스턴스 데이터 (3,055 트리플 라이브)
> **원본**: `A_kg-agent/ontology/sample_data_v0.ttl`, `sample_data_v1.ttl`, `sample_data_v2_korean.ttl`, `auto_tagged_v0.ttl`
> **상태**: Apache Jena Fuseki 5.4.0 (`/moodia` dataset, in-memory)

---

## 1. 적재 요약

| 출처 파일 | 용도 | 트리플 |
|---|---|---:|
| `moodia_v1.ttl` | 스키마 v1 (7 클래스 + 8 ObjectProperty) | 253 |
| `sample_data_v0.ttl` | 5곡·3아티스트 mini sample (Aurora/Nova/Echo) | 161 |
| `moodia_v2.ttl` | 스키마 v2 (NER 4 신규 클래스 + 5 ObjectProperty) | 348 |
| `sample_data_v1.ttl` | Person/Agency/Place 인스턴스 v2 | 211 |
| `auto_tagged_v0.ttl` | 365 LyricSentence + 자동 태깅 (B → A) | 2,193 |
| `sample_data_v2_korean.ttl` | 한국 가요 15곡 가상 데이터 | 409 |
| **중복 제거 후 합계** | | **3,055** |

---

## 2. 인스턴스 통계 (라이브 SPARQL COUNT)

```
| 클래스          | 개수  | 비고                                       |
|-----------------|------:|--------------------------------------------|
| ms:Song         |    15 | 한국 가요 가상 + Aurora/Nova/Echo mini      |
| ms:Artist       |     5 | LunaQ, NovaK, EchoG, HwaB, RioP            |
| ms:Album        |    11 | Skylight, Starlit, Echoes of 90s, ...      |
| ms:Genre        |     7 | kpop, kpop_idol, kpop_hiphop, ballad, ...  |
| ms:Mood         |     6 | joy/sadness/anger/anxiety/hurt/embarrass   |
| ms:LyricsTheme  |    12 | love/breakup/dream/nature/youth/nostalgia/ |
|                 |       | comfort/freedom/resistance/daily/longing/  |
|                 |       | season                                     |
| ms:Era          |     3 | era_2010s, era_2020s (sample_data_v2 적재) |
| ms:Person       |     3 | 김 작곡가 / 이 작사가 / 박 프로듀서          |
| ms:Agency       |     3 | 알파 / 베타 / 감마 (가상 소속사)             |
| ms:Place        |     3 | 서울 / 한강 / 부산                          |
| ms:LyricSentence|   365 | B 자동 태깅 결과                            |
|-----------------|------:|--------------------------------------------|
| (Event)         |     0 | P3 — 후속 적재                              |
```

> **저작권 회피** — 모든 곡·아티스트·앨범·인물은 가상이며, 실제 가수명이나 곡명은 사용하지 않음. 4차 스프린트에서 멜론 메타데이터 ETL로 실데이터 ≥ 100곡 적재 예정.

---

## 3. 한국 가요 15곡 인스턴스 (sample_data_v2_korean.ttl)

| Song URI | 제목 (한/영) | Artist | 장르 | Mood | LyricsTheme | Era |
|---|---|---|---|---|---|---|
| `msd:song_dawn_chaser` | 새벽을 좇는 자 / Dawn Chaser | LunaQ | kpop_idol | joy | dream | 2020s |
| `msd:song_fading_letter` | 지워진 편지 / Fading Letter | LunaQ | ballad | sadness | breakup | 2020s |
| `msd:song_neon_dream` | 네온의 꿈 / Neon Dream | NovaK | dance | joy | youth | 2020s |
| `msd:song_storm_inside` | 마음의 폭풍 / Storm Inside | NovaK | kpop_hiphop | anger | youth | 2020s |
| `msd:song_old_radio` | 낡은 라디오 / Old Radio | EchoG | ballad | sadness | nostalgia | 2010s |
| `msd:song_river_walk` | 한강 산책 / River Walk | HwaB | indie | joy | nature | 2020s |
| `msd:song_blue_room` | 푸른 방 / Blue Room | HwaB | rnb | hurt | breakup | 2020s |
| `msd:song_first_snow` | 첫눈 / First Snow | LunaQ | ballad | joy | love | 2020s |
| `msd:song_dream_walk` | 꿈을 걷다 / Dream Walk | RioP | kpop_idol | joy | dream | 2020s |
| `msd:song_lonely_busan` | 외로운 부산 / Lonely Busan | NovaK | indie | sadness | breakup | 2020s |
| `msd:song_brave_heart` | 용감한 마음 / Brave Heart | NovaK | kpop_hiphop | anger | dream | 2020s |
| `msd:song_quiet_morning` | 조용한 아침 / Quiet Morning | HwaB | indie | joy | comfort | 2020s |
| `msd:song_starry_road` | 별빛 길 / Starry Road | RioP | kpop_idol | joy | dream | 2020s |
| `msd:song_winter_letter` | 겨울 편지 / Winter Letter | LunaQ | ballad | hurt | breakup | 2020s |
| `msd:song_youth_anthem` | 청춘 찬가 / Youth Anthem | NovaK | dance | joy | youth | 2020s |

### 3.1 추가 메타데이터 예 (1곡 발췌 — Dawn Chaser)

```turtle
msd:song_dawn_chaser a ms:Song ;
    rdfs:label "Dawn Chaser"@en, "새벽을 좇는 자"@ko ;
    ms:title "Dawn Chaser" ;
    ms:bpm 120 ;
    ms:musicalKey "C major" ;
    ms:releasedDate "2021-05-08"^^xsd:date ;
    ms:durationSeconds 215 ;
    ms:performedBy msd:artist_LunaQ ;
    ms:inAlbum msd:album_skylight ;
    ms:hasGenre msd:genre_kpop_idol ;
    ms:hasMood msd:mood_joy ;
    ms:hasLyricsTheme msd:theme_dream ;
    ms:composedBy msd:person_kim_composer ;
    ms:wroteLyricsBy msd:person_lee_lyricist ;
    ms:mentionsPlace msd:place_seoul ;
    ms:hasEra msd:era_2020s ;
    ms:lyrics "새벽 하늘 별빛 따라 너에게 달려가" .
```

---

## 4. Artist 인스턴스 (5명, 가상 코드명)

| Artist URI | 한국명 | 영문 | 데뷔 | 소속사 |
|---|---|---|---|---|
| `msd:artist_LunaQ` | 루나Q | LunaQ | 2018 | 알파 엔터 |
| `msd:artist_NovaK` | 노바K | NovaK | 2020 | 베타 뮤직 |
| `msd:artist_EchoG` | 에코G | EchoG | 2015 | 감마 레이블 |
| `msd:artist_HwaB` | 화비 | HwaB | 2019 | 알파 엔터 |
| `msd:artist_RioP` | 리오P | RioP | 2021 | 베타 뮤직 |

### 4.1 영향 관계 (`ms:influencedBy`)

```
msd:artist_NovaK ms:influencedBy msd:artist_EchoG .
msd:artist_LunaQ ms:influencedBy msd:artist_EchoG .
msd:artist_HwaB  ms:influencedBy msd:artist_LunaQ .
msd:artist_RioP  ms:influencedBy msd:artist_NovaK .
```

---

## 5. Album 인스턴스 (8장)

| Album URI | 제목 | 발매일 |
|---|---|---|
| `msd:album_skylight` | Skylight | 2021-05-08 |
| `msd:album_starlit` | Starlit | 2020-09-12 |
| `msd:album_echoes90s` | Echoes of 90s | 2019-03-21 |
| `msd:album_neon_city` | Neon City | 2022-07-14 |
| `msd:album_spring_letter` | Spring Letter | 2023-04-02 |
| `msd:album_blue_hour` | Blue Hour | 2020-11-18 |
| `msd:album_dream_walk` | Dream Walk | 2022-02-25 |
| `msd:album_first_winter` | First Winter | 2023-12-08 |

---

## 6. Person / Agency / Place (v2 NER 신규)

### 6.1 Person — 3명

| URI | 한국명 | 역할 |
|---|---|---|
| `msd:person_kim_composer` | 김 작곡가 | composer |
| `msd:person_lee_lyricist` | 이 작사가 | lyricist |
| `msd:person_park_producer` | 박 프로듀서 | producer |

### 6.2 Agency — 3개 (가상)

| URI | 한국명 |
|---|---|
| `msd:agency_alpha` | 알파 엔터테인먼트 |
| `msd:agency_beta` | 베타 뮤직 |
| `msd:agency_gamma` | 감마 레이블 |

### 6.3 Place — 3개

| URI | 한국명 | 영문 | 유형 |
|---|---|---|---|
| `msd:place_seoul` | 서울 | Seoul | city |
| `msd:place_hangang` | 한강 | Han River | river |
| `msd:place_busan` | 부산 | Busan | city |

### 6.4 가사 속 지명 매핑 (`ms:mentionsPlace`)

| Song | Place |
|---|---|
| `msd:song_dawn_chaser` | `msd:place_seoul` |
| `msd:song_neon_dream` | `msd:place_seoul` |
| `msd:song_river_walk` | `msd:place_hangang` |
| `msd:song_lonely_busan` | `msd:place_busan` |

---

## 7. similarTo · featuredIn 관계 (mini 그래프)

### 7.1 similarTo (Symmetric Property)

```
song_dawn_chaser  ↔  song_neon_dream
song_fading_letter ↔  song_old_radio
song_blue_room    ↔  song_winter_letter
song_river_walk   ↔  song_quiet_morning
song_dream_walk   ↔  song_starry_road
song_brave_heart  ↔  song_youth_anthem
song_lonely_busan ↔  song_fading_letter
song_first_snow   ↔  song_dawn_chaser
```

### 7.2 featuredIn

```
artist_HwaB  ms:featuredIn  song_starry_road
artist_RioP  ms:featuredIn  song_dream_walk
artist_LunaQ ms:featuredIn  song_dawn_chaser
artist_EchoG ms:featuredIn  song_old_radio
```

---

## 8. LyricSentence 자동 태깅 결과 (365 인스턴스)

> **출처**: B 5 PLM Per-Emotion-Weighted 앙상블 (best F1 0.861)

### 8.1 LyricsTheme 분포 (라이브 GROUP BY 결과)

| 테마 | 개수 | 비율 |
|---|---:|---:|
| daily (일상) | 264 | 72.3% |
| love (사랑) | 32 | 8.8% |
| nature (자연) | 19 | 5.2% |
| nostalgia (추억) | 17 | 4.7% |
| breakup (이별) | 13 | 3.6% |
| dream (꿈/희망) | 11 | 3.0% |
| freedom (자유) | 9 | 2.5% |
| longing (그리움) | 3 | 0.8% |
| comfort (위로) | 2 | 0.5% |
| season (계절) | 1 | 0.3% |
| **합계** | **365** | **100%** |

> **편향 진단** — daily 72.3%는 룰 기반 분류기의 fallback이 우세함을 의미. 4차 스프린트 BERTopic 자동 발견으로 fallback 비율 ↓ 목표.

### 8.2 트리플 예시

```turtle
msd:sentence_001 a ms:LyricSentence ;
    rdfs:label "그리워만 할까 걷다가 보면 항상 이렇게 너를"@ko ;
    ms:hasMood msd:mood_sadness ;
    ms:hasLyricsTheme msd:theme_longing ;
    ms:taggingConfidence "0.87"^^xsd:float ;
    ms:taggedBy msd:method_per_emotion_weighted_ensemble .
```

### 8.3 Mood 분포 (시드 데이터 통계 기반)

| Mood | 시드 (3,431) | 자동 태깅 365 (예상 비율 유사) |
|---|---:|---:|
| 기쁨 (joy) | 32.1% | (분포 미공표) |
| 슬픔 (sadness) | 15.5% | |
| 분노 (anger) | 14.6% | |
| 상처 (hurt) | 13.9% | |
| 당황 (embarrassment) | 12.7% | |
| 불안 (anxiety) | 11.2% | |

---

## 9. 적재 절차 (재현 가능)

```bash
BASE=/home/hj/research/sw_engineering/A_kg-agent

# 1. Fuseki 가동
bash $BASE/triplestore/run/start_fuseki.sh

# 2. 스키마 적재
curl -X POST -H "Content-Type: text/turtle" \
  --data-binary @$BASE/ontology/moodia_v1.ttl \
  http://localhost:3030/moodia/data?default

curl -X POST -H "Content-Type: text/turtle" \
  --data-binary @$BASE/ontology/moodia_v2.ttl \
  http://localhost:3030/moodia/data?default

# 3. 인스턴스 적재 (한국 가요 + Person/Agency/Place + 자동 태깅)
for f in sample_data_v0.ttl sample_data_v1.ttl sample_data_v2_korean.ttl auto_tagged_v0.ttl ; do
  curl -X POST -H "Content-Type: text/turtle" \
    --data-binary @$BASE/ontology/$f \
    http://localhost:3030/moodia/data?default
done

# 4. 검증
curl -G http://localhost:3030/moodia/sparql \
  --data-urlencode "query=SELECT (COUNT(*) AS ?n) WHERE { ?s ?p ?o }" \
  -H "Accept: application/sparql-results+json"
# → {"head":{"vars":["n"]},"results":{"bindings":[{"n":{"value":"3055"...}}]}}
```

---

## 10. 4차 스프린트 A-Box 확장 계획

| 항목 | 목표 |
|---|---|
| 멜론 실데이터 ETL | ≥ 100곡 메타데이터 |
| `ms:partOf` (LyricSentence → Song) | 365 LyricSentence 모두 source song 식별 |
| Event 인스턴스 (P3) | 가사 NER EV 결과 → 10개 이상 |
| Person 자동 mint (KLUE-NER) | ≥ 50명 작곡가/작사가/프로듀서 |
| TDB2 영구 모드 | 재시작 시 데이터 보존 |
