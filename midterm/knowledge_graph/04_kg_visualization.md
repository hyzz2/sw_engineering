# 지식그래프 — 시각화 결과

> **대상**: Moodia KG v2.0.0 (3,055 트리플 라이브) 시각화
> **출처**: `A_kg-agent/ontology/KG_STRUCTURE.md` ER, `triplestore/run/query_results/*`, 라이브 SPARQL 결과
> **렌더링 도구**: 텍스트 ASCII (Markdown), Protégé / WebVOWL / GraphDB Workbench / `graphview` (Flutter) 호환

---

## 1. 전체 ER 다이어그램 (T-Box)

```
                                           ┌──────────────┐
                                           │  Agency      │
                                           │  (소속사)    │
                                           └──────▲───────┘
                                                  │ signedWith
                            ┌──────────────┐      │       ┌──────────────┐
                            │   Era        │      │       │   Person     │
                            │  (시대)      │      │       │ (작곡/작사)  │
                            └──────▲───────┘      │       └──────▲───────┘
                                   │ hasEra       │              │ composedBy / wroteLyricsBy / producedBy
                                   │              │              │
                       ┌───────────┴────┐    ┌────┴──────┐       │
                       │     Song       │◀───┤  Artist   │───────┘
                       │ (곡)           │    │ (가수)    │
                       └─┬──┬──┬──┬──┬──┘    └──▲────┬───┘
                         │  │  │  │  │          │    │ influencedBy
        performedBy ─────┘  │  │  │  │          │    │ (Artist→Artist)
        inAlbum ────────────┤  │  │  │          │    │
                            │  │  │  │          │    └────┘
                            ▼  │  │  │          │
                       ┌────────┴──┐│  │          │ featuredIn (Artist→Song)
                       │   Album   ││  │          │
                       └───────────┘│  │          │
                                    │  │          │
        hasGenre ───────────────────┘  │          │
        ┌───────────┐                  │          │
        │   Genre   │ skos:broader     │          │
        │ (장르)    │◀─────────────────┘          │
        └───────────┘                             │
                                                  │
        hasMood ──────────────────────────────────┤
        ┌───────────┐                             │
        │   Mood    │                             │
        │ (감정)    │                             │
        └───────────┘                             │
                                                  │
        hasLyricsTheme ───────────────────────────┤
        ┌──────────────┐                          │
        │ LyricsTheme  │                          │
        │ (주제)       │                          │
        └──────────────┘                          │
                                                  │
        mentionsPlace ────────────────────────────┤
        ┌───────────┐                             │
        │  Place    │                             │
        └───────────┘                             │
                                                  │
        similarTo (Symmetric: Song ↔ Song) ───────┘

       ┌──────────────────┐
       │  LyricSentence   │  ← B 자동 태깅 결과 (365건)
       │ (가사 문장)      │
       └─┬─────┬──────────┘
         │     │ hasMood (B 5 PLM 앙상블)
         │     │ hasLyricsTheme (룰 분류기)
         │     │
         ▼     ▼
       (Mood, LyricsTheme)
```

---

## 2. 한국 가요 15곡 + 5 아티스트 노드-엣지 그래프 (A-Box 시각화)

```
                          ┌─────────────────────────┐
                          │  Genre 계층 (SKOS)        │
                          │  korean_popular           │
                          │   ├─ kpop                 │
                          │   │   ├─ kpop_idol        │
                          │   │   ├─ kpop_hiphop      │
                          │   │   └─ dance            │
                          │   ├─ ballad               │
                          │   ├─ indie                │
                          │   └─ rnb                  │
                          └────────────▲──────────────┘
                                       │ hasGenre
                  ┌────────────────────┼─────────────────────┐
                  │                    │                     │
                  ▼                    ▼                     ▼
      ┌────────────────┐    ┌────────────────┐    ┌────────────────┐
      │ song_dawn_     │    │ song_neon_     │    │ song_old_      │
      │  chaser (joy)  │~~~~│  dream (joy)   │    │  radio (sad)   │
      │ hasEra 2020s   │ similarTo               │ hasEra 2010s   │
      └─┬──────┬───────┘    └─────┬──────────┘    └────────┬──────┘
        │      │                  │                        │
   performedBy │                  │                  performedBy
        ▼      │ inAlbum          ▼                        ▼
   ┌───────────┴──┐         ┌──────────┐         ┌─────────────┐
   │ artist_LunaQ │         │artist_   │         │ artist_EchoG│
   │  (KR, 2018)  │         │ NovaK    │         │  (KR, 2015) │
   └───┬──────────┘         │(KR,2020) │         └─────────────┘
       │ signedWith         └────┬─────┘                ▲
       ▼                         │ signedWith            │ influencedBy
   ┌──────────────┐              ▼                      │
   │ agency_alpha │          ┌──────────────┐           │
   │ (알파엔터)    │          │ agency_beta  │           │
   └──────────────┘          │ (베타뮤직)    │           │
                             └──────────────┘           │
        ┌──────────────┐                                │
        │ artist_HwaB  │ influencedBy (LunaQ)           │
        │ (KR, 2019)   │────────────────────────────────│
        └─────┬────────┘                                │
              │ performedBy                             │
              ▼                                         │
        ┌──────────────┐                                │
        │ song_river_  │                                │
        │  walk        │                                │
        │ mentionsPlace├──▶ msd:place_hangang (한강)    │
        └──────────────┘                                │
                                                        │
        ┌──────────────┐                                │
        │ artist_RioP  │ influencedBy (NovaK)           │
        │ (KR, 2021)   │────────────────────────────────│
        └──────────────┘                                │
                                                        │
                       ┌────────────────────────────────┘
                       │ (NovaK influencedBy EchoG)
```

> 노드 5 아티스트 + 15 곡 + 8 앨범 + 7 장르 + 6 Mood + 12 Theme + 3 Era + 3 Person + 3 Agency + 3 Place = **65 시각 노드**, 엣지는 ≈ 200+ (similarTo 8 + influencedBy 4 + featuredIn 4 + performedBy 15 + inAlbum 15 + hasGenre 15 + hasMood 15 + hasTheme 15 + hasEra 15 + composedBy 4 + wroteLyricsBy 2 + signedWith 5 + mentionsPlace 4 ≈ 121).

---

## 3. similarTo 그래프 (8 엣지, 대칭)

```
                ┌─────────────────────┐
                │   Dawn Chaser       │
                │  (LunaQ, 2020s)     │
                │  joy / dream        │
                └────────┬────────────┘
                         │ similarTo
                         │
            ┌────────────┴───────────┐
            │                        │
    ┌───────▼────────┐    ┌──────────▼──────┐
    │  Neon Dream    │    │   First Snow    │
    │ (NovaK, 2020s) │    │ (LunaQ, 2020s)  │
    │  joy / youth   │    │  joy / love     │
    └────────────────┘    └─────────────────┘

       ┌──────────────────┐    ┌──────────────────┐
       │  Fading Letter   │~~~~│   Old Radio      │~~~ similarTo
       │ (LunaQ, 2020s)   │    │ (EchoG, 2010s)   │
       │  sadness/breakup │    │  sadness/        │
       │                  │    │  nostalgia       │
       └────────┬─────────┘    └──────────────────┘
                │ similarTo
                │
       ┌────────▼─────────┐
       │  Lonely Busan    │
       │ (NovaK, 2020s)   │
       │  sadness/breakup │
       └──────────────────┘

   ┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
   │  Blue Room       │~~~~│  Winter Letter   │    │  Brave Heart     │~~ Youth Anthem
   │ (HwaB, 2020s)    │    │ (LunaQ, 2020s)   │    │ (NovaK, 2020s)   │
   │  hurt / breakup  │    │  hurt / breakup  │    │  anger / dream   │
   └──────────────────┘    └──────────────────┘    └──────────────────┘

   ┌──────────────────┐~~~~┌──────────────────┐
   │  River Walk      │    │  Quiet Morning   │
   │ (HwaB, 2020s)    │    │ (HwaB, 2020s)    │
   │  joy / nature    │    │  joy / comfort   │
   └──────────────────┘    └──────────────────┘

   ┌──────────────────┐~~~~┌──────────────────┐
   │  Dream Walk      │    │  Starry Road     │
   │ (RioP, 2020s)    │    │ (RioP, 2020s)    │
   │  joy / dream     │    │  joy / dream     │
   └──────────────────┘    └──────────────────┘
```

---

## 4. influencedBy 영향 그래프 (4 엣지)

```
                    ┌────────────────┐
                    │  artist_EchoG  │  (씨드)
                    │  (KR, 2015)    │
                    └─┬──────────────┘
                      │
        influencedBy ◀┴────▶ influencedBy
        ┌─────────────┐     ┌─────────────┐
        │artist_NovaK │     │artist_LunaQ │
        │ (KR, 2020)  │     │ (KR, 2018)  │
        └──────┬──────┘     └──────┬──────┘
               │                   │
   influencedBy│                   │influencedBy
               ▼                   ▼
        ┌─────────────┐     ┌─────────────┐
        │artist_RioP  │     │artist_HwaB  │
        │ (KR, 2021)  │     │ (KR, 2019)  │
        └─────────────┘     └─────────────┘
```

---

## 5. LyricSentence 자동 태깅 분포 (365 인스턴스)

### 5.1 Theme 분포 막대그래프

```
theme_daily      ████████████████████████████████████████████████████████████████  264 (72.3%)
theme_love       ████████                                                            32 ( 8.8%)
theme_nature     █████                                                               19 ( 5.2%)
theme_nostalgia  ████                                                                17 ( 4.7%)
theme_breakup    ███                                                                 13 ( 3.6%)
theme_dream      ███                                                                 11 ( 3.0%)
theme_freedom    ██                                                                   9 ( 2.5%)
theme_longing    ▏                                                                    3 ( 0.8%)
theme_comfort    ▏                                                                    2 ( 0.5%)
theme_season     ▏                                                                    1 ( 0.3%)
                 0                                                                  264
```

> **편향 분석**: daily(일상) 72.3% 우세 → 룰 분류기의 fallback 비율이 높음. 4차 스프린트 BERTopic 자동 발견으로 보강 예정.

### 5.2 시드 데이터 Mood 분포 (3,431 6-class)

```
기쁨(joy)   ██████████████████████████████████  1103 (32.1%)
슬픔(sad)   ████████████████                     531 (15.5%)
분노(anger) ██████████████                       500 (14.6%)
상처(hurt)  █████████████                        478 (13.9%)
당황(emb)   ████████████                         435 (12.7%)
불안(anx)   ███████████                          384 (11.2%)
            0          200    400    600    800   1000  1200
```

---

## 6. SPARQL 쿼리 결과 그래프 (라이브)

### 6.1 S5 — 전체 통계 (집계)

```
            ┌─────────┐
            │  Songs  │  =  5
            └────┬────┘
                 │
            ┌────▼────┐
            │ Artists │  =  3   (Aurora, Nova, Echo)
            └─────────┘
```

### 6.2 S2 — 슬픈 곡 (sample_data_v0)

```
        msd:mood_sadness
              │
              │ hasMood
       ┌──────┴──────┐
       │             │
       ▼             ▼
 Fading Letter   Old Radio
   (LunaQ)       (EchoG)
```

### 6.3 S4 — Nova가 영향받은 아티스트의 곡 (2-hop)

```
   msd:artist_NovaK
        │ influencedBy
        ▼
   msd:artist_EchoG
        │
        │ ◀─ performedBy
        │
        ▼
   msd:song_old_radio (Old Radio)
```

---

## 7. C 프론트엔드 graphview 시각화 미리보기

> **렌더링 라이브러리**: `graphview ^1.x` (Flutter)
> **사용처**: `lib/screens/song_detail_screen.dart`
> **레이아웃**: SugiyamaConfiguration (계층) 또는 BuchheimWalker (트리)

### 7.1 song_detail 1-hop POC (예: `msd:song_dawn_chaser`)

```
                  ┌────────────────────┐
                  │  msd:song_         │
                  │   dawn_chaser      │  ← 중심 노드
                  │   (Dawn Chaser)    │
                  └─┬──┬──┬──┬──┬──┬──┘
                    │  │  │  │  │  │
            performedBy │  │  │  │  composedBy
                    │ inAlbum│  │  │
                    │  │  │  │  │  │ wroteLyricsBy
              hasGenre │  │  │  │
                    │  │  │  │  │  │ mentionsPlace
                    │  │  hasMood  │
                    │  │  │  │  │  │ hasEra
                    │  │  │  │ hasLyricsTheme
                    ▼  ▼  ▼  ▼  ▼  ▼
                 LunaQ Skylight kpop_idol joy dream Seoul ...
```

### 7.2 인터랙션

- 노드 탭 → 해당 엔티티 상세 화면으로 이동
- pinch-to-zoom / pan 제스처
- 색상 코드: `Song`=핑크, `Artist`=보라, `Mood`=오렌지, `Genre`=청록, `LyricsTheme`=노랑

---

## 8. WebVOWL 외부 시각화 호환

`moodia_v2.ttl`은 표준 OWL 2 + SKOS 구조이므로 다음 도구에서 즉시 시각화 가능:

| 도구 | 용도 | URL |
|---|---|---|
| Protégé | 데스크톱 OWL 편집기 | https://protege.stanford.edu/ |
| WebVOWL | 브라우저 OWL 시각화 | http://www.visualdataweb.de/webvowl/ |
| GraphDB Workbench | 트리플 탐색 | (Ontotext 별도 라이선스) |
| Stardog Studio | 엔터프라이즈 | (Stardog 별도 라이선스) |

**적용 방법**:
1. WebVOWL 사이트에 접속 → "Upload" 메뉴
2. `A_kg-agent/ontology/moodia_v2.ttl` 업로드
3. 자동 렌더링 — 11 클래스, 15 ObjectProperty, SKOS 장르 계층 표시

---

## 9. 시각화 산출물 위치

| 산출물 | 경로 | 설명 |
|---|---|---|
| ER 다이어그램 (텍스트) | `A_kg-agent/ontology/KG_STRUCTURE.md` §7 | 본 문서 §1과 동일 |
| 구조 명세 | `A_kg-agent/ontology/KG_STRUCTURE.md` | 11클래스·15관계·SKOS 계층 |
| 한국 가요 데이터 | `A_kg-agent/ontology/sample_data_v2_korean.ttl` | 15곡 본 다이어그램의 노드 |
| 자동 태깅 결과 | `A_kg-agent/ontology/auto_tagged_v0.ttl` | 365 LyricSentence × Mood × Theme |
| SPARQL 결과 JSON | `A_kg-agent/triplestore/run/query_results/*.json` | S1~S5, orig 1~8 |
| DESCRIBE Turtle | `A_kg-agent/triplestore/run/query_results/sample_describe_dawnchaser.ttl` | 1곡 전체 그래프 |
| Flutter 그래프 위젯 | `C_frontend-agent/moodia_app/lib/screens/song_detail_screen.dart` | graphview 1-hop 렌더 |

---

## 10. 향후 시각화 (4차 이상)

| 항목 | 4차 목표 |
|---|---|
| 멜론 실데이터 100곡 KG 그래프 | 실제 노드 ≥ 200개 시각화 |
| 3-hop 인터랙티브 탐색 | C `graphview` SugiyamaConfiguration |
| KG Embedding 2D 임베딩 시각화 | t-SNE / UMAP, similarTo 클러스터 |
| LyricSentence ↔ Song `partOf` 시각화 | 곡 단위 sentence 묶음 |
| Place 지리 매핑 (Optional) | 한강·서울·부산 → 지도 위 노드 |
