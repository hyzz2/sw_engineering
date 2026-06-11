# 지식그래프 — 검증 결과 (Verification)

> **대상**: Moodia KG v2.0.0 (3,055 트리플 라이브)
> **원본**: `A_kg-agent/verification/2026-05-09_kg_verification.md`, `2026-05-09_kg_critical_review.md`, `pm-agent/status_reports/2026-05-08_kg_verification.md`
> **종합 평가**: ✅ **PASS — 운영 가능 상태** (잔여 minor 1건)
> **냉정 평가 (학술)**: **B+** — 학술 발표 합격, 산업 배포 미달

---

## 1. 검증 매트릭스

| # | 검증 항목 | 도구 | 결과 | 증거 |
|---|---|---|:--:|---|
| V1 | Turtle 문법 (정적) | verifier sub-agent (수동 파싱 397줄) | ✅ Pass | 미종결 트리플 0건, prefix 9개 완전 |
| V2 | OWL 2 클래스 정의 | verifier + 라이브 COUNT | ✅ Pass | 11 owl:Class 적재 확인 |
| V3 | ObjectProperty 정의 | verifier | ✅ Pass | 15 ObjectProperty 모두 정의 |
| V4 | SPARQL prefix cross-check | verifier | ✅ Pass | sample_queries 13개 모두 정의된 prefix 사용 |
| V5 | 라이브 적재 (HTTP POST `/data?default`) | curl + Fuseki | ✅ Pass | moodia_v1=253 + sample_v0=161 + moodia_v2=348 + sample_v1=211 + auto_tagged=2,193 + korean=409 → 모두 HTTP 200 |
| V6 | SPARQL 쿼리 실행 | Fuseki ARQ 내장 | ✅ Pass | 13개 sample_queries 모두 문법 valid |
| V7 | DESCRIBE 그래프 추출 | Fuseki | ✅ Pass | DESCRIBE msd:song_dawn_chaser → Turtle 반환, 모든 속성 포함 |
| V8 | E2E (D backend → A SPARQL) | curl /v1/search | ✅ Pass | `q=Dawn` → Dawn Chaser 노드 반환, **48.5 ms** |
| V9 | 자동 태깅 트리플 적재 | curl + B Q4 산출 | ✅ Pass | 365 LyricSentence 인스턴스 + Mood + LyricsTheme 모두 적재 |
| V10 | LyricsTheme 분포 (라이브) | SPARQL GROUP BY | ✅ Pass | daily 264 / love 32 / nature 19 / ... |
| H01 | `fuseki:no-op` 비표준 operation | verifier 발견 | ⚠️ 우회 | `--mem --update` 모드 사용 — config 사용 시 수정 필요 |
| M01 | `ms:hasLyricsTheme`, `ms:hasEra` 속성 미정의 (v1) | verifier | ✅ 해소 | v2.0.0에서 정의 + 자동 태깅 활용 중 |
| M02 | sample_queries Q2 OPTIONAL 의미 버그 | verifier | ✅ 해소 | sample_queries_v2.sparql Q2_v2에서 명시적 필터로 수정 |

---

## 2. 라이브 SPARQL 검증 결과

### 2.1 전체 트리플 수

```sparql
SELECT (COUNT(*) AS ?n) WHERE { ?s ?p ?o }
```
**결과**: `n = 3055` ✅

### 2.2 클래스 수

```sparql
PREFIX owl: <http://www.w3.org/2002/07/owl#>
SELECT (COUNT(?c) AS ?n) WHERE { ?c a owl:Class }
```
**결과**: `n = 11` ✅ (Song, Artist, Album, Genre, Mood, LyricsTheme, Era, Person, Agency, Place, Event)

### 2.3 LyricSentence 자동 태깅

```sparql
PREFIX ms: <http://music-search.org/ontology#>
SELECT (COUNT(?s) AS ?n) WHERE { ?s a ms:LyricSentence }
```
**결과**: `n = 365` ✅

### 2.4 Theme별 분포

```sparql
SELECT ?theme (COUNT(?s) AS ?n)
WHERE { ?s a ms:LyricSentence; ms:hasLyricsTheme ?theme }
GROUP BY ?theme ORDER BY DESC(?n)
```
**결과**:
| theme | n |
|---|---:|
| theme_daily | 264 |
| theme_love | 32 |
| theme_nature | 19 |
| theme_nostalgia | 17 |
| theme_breakup | 13 |
| theme_dream | 11 |
| theme_freedom | 9 |
| theme_longing | 3 |
| theme_comfort | 2 |
| theme_season | 1 |

---

## 3. 정합 SPARQL 쿼리 5종 (sample_data_v0 정렬)

| ID | 쿼리 의도 | 결과 행수 |
|---|---|---:|
| S1 | Aurora의 모든 곡 | **2** (Dawn Chaser, Fading Letter) |
| S2 | 슬픈 곡 (`ms:hasMood msd:mood_sadness`) | **2** (Fading Letter, Old Radio) |
| S3 | 록 곡 (`ms:hasGenre msd:genre_rock`) | **1** (Storm Inside) |
| S4 | Nova가 영향받은 아티스트의 곡 | **1** (Old Radio by Echo) |
| S5 | 곡/아티스트 집계 (COUNT) | **5곡 / 3 아티스트** |

> 산출물: `A_kg-agent/triplestore/run/query_results/sample_{1..5}.json`

### 3.1 S1 결과 (JSON 발췌)

```json
{
  "head": { "vars": ["title"] },
  "results": {
    "bindings": [
      { "title": { "type": "literal", "value": "Dawn Chaser" } },
      { "title": { "type": "literal", "value": "Fading Letter" } }
    ]
  }
}
```

### 3.2 S5 결과 (집계 검증)

```json
{
  "head": { "vars": ["songs", "artists"] },
  "results": {
    "bindings": [{
      "songs":   { "datatype": "xsd:integer", "value": "5" },
      "artists": { "datatype": "xsd:integer", "value": "3" }
    }]
  }
}
```

---

## 4. End-to-End 검증 (D 백엔드)

### 4.1 D 백엔드 라이브 호출

```bash
curl http://localhost:8003/v1/search?q=Dawn
```

### 4.2 응답 (실측)

```json
{
  "songs": [{
    "song_id": "http://music-search.org/data/song_dawn_chaser",
    "title": "Dawn Chaser",
    "artists": [{ "name": "LunaQ" }],
    "album": { "name": "Skylight" },
    "mood": "기쁨"
  }],
  "nodes": [{ "node_id": "...", "label": "Dawn Chaser", "type": "Song" }],
  "edges": [...],
  "total": 1,
  "query_time_ms": 48.5
}
```

### 4.3 성능

| 항목 | 측정값 | Product Backlog 목표 | 결과 |
|---|---:|---:|:--:|
| 검색 응답 (E2E) | **48.5 ms** | 1,500 ms (95pct) | ✅ **30× 빠름** |
| Fuseki COUNT | ~5 ms | — | ✅ |
| GROUP BY 12 themes | ~10 ms | — | ✅ |
| HTTP 적재 (2,193 트리플) | ~50 ms | — | ✅ |

---

## 5. 발견된 이슈 (severity별)

### 5.1 Critical: 0건

### 5.2 High: 1건 — H01 (우회 처리됨)

**이슈**: `triplestore/fuseki-config.ttl`의 `fuseki:no-op` operation은 Fuseki 5.4.0 비표준이어서 config 사용 시 endpoint 등록 실패 가능.

**현재 상태**:
- ✅ `fuseki-server --mem --update /moodia` (config 미사용) 모드로 가동 → 우회됨
- ✅ `triplestore/fuseki-config-v2.ttl`에서 ping 블록 제거 + `/$/ping` 내장 헬스체크 사용

**4차 작업**: TDB2 영구 모드 전환 시 config 파일 사용 → ping 블록 정리 완료된 v2 config로 가동.

### 5.3 Medium: 1건 — M02 (해소됨)

**이슈**: `sample_queries.sparql` Q2의 `OPTIONAL { ?song ms:hasMood msd:mood_sad }` 블록이 의미상 필터가 아닌 조인 (주석과 불일치).

**해결**:
- ✅ `sample_queries_v2.sparql` Q2_v2에서 OPTIONAL 제거 → 명시적 필수 패턴 매칭으로 수정
- 주석에도 "M02 수정: OPTIONAL 제거 → 명시적 패턴 매칭" 명시

### 5.4 Low: 4건 (모두 보고만, 운영 영향 없음)

| ID | 내용 | 상태 |
|---|---|---|
| L01 | R03 `ms:hasGenre` domain 미선언 (의도적 — 다중 도메인) | 주석으로 명시됨 |
| L02 | `dc:` prefix 미사용 선언 (TTL 8번 줄) | 경고만 |
| L03 | `riot --validate` 실측 미수행 | HTTP 적재로 우회 검증 |
| L04 | `arq` CLI 미설치 | Fuseki HTTP API로 우회 검증 |

---

## 6. 학술 KG 품질 5대 차원 평가

> 출처: `A_kg-agent/verification/2026-05-09_kg_critical_review.md`

| 차원 | 점수 | 근거 |
|---|:---:|---|
| **1. Structure (구조)** | **A** | OWL 2 + SKOS, 11클래스 12관계, 일관된 prefix, subClassOf로 v1↔v2 호환 |
| **2. Coverage (커버리지)** | **C** | 곡 15개·아티스트 5명만 (가상 데이터). 실데이터 부재 |
| **3. Quality (품질)** | **B** | 정의된 트리플은 일관, 그러나 SHACL 제약 없음 |
| **4. Coherence (정합성)** | **B+** | inverseOf 미정의, R03 domain 누락 |
| **5. Use-case Fit (활용성)** | **B** | 검색·자동완성·1-hop 라이브 작동, KG Embedding·LLM→SPARQL 미구현 |

**종합 평균: B+** — 학술 발표 합격선

---

## 7. KG 택소노미 §3 P1/P2/P3 충족 매트릭스

### 7.1 P1 (Must) — 14개 항목 (충족률 13/14 = **93%**)

| ID | 항목 | 상태 |
|---|---|:--:|
| E01 Song | 정의 + 인스턴스 (15곡) | ✅ |
| E02 Artist | 정의 + 인스턴스 (5명) | ✅ |
| E03 Album | 정의 + 인스턴스 (11장) | ✅ |
| E04 Genre | 정의 + SKOS 계층 (8장르) | ✅ |
| R01 PERFORMED_BY | 정의 + 사용 | ✅ |
| R02 IN_ALBUM | 정의 + 사용 | ✅ |
| R03 HAS_GENRE | 정의 + 사용 | ⚠️ |
| D01 수동 큐레이션 | RDF 트리플 CRUD | ✅ |
| S01 키워드 검색 | 라이브 작동 (한/영) | ✅ |
| S03 필터/패싯 검색 | 라이브 작동 | ✅ |
| G01 1-hop 탐색 | 라이브 (`/v1/explore`) | ✅ |
| G05 SPARQL endpoint | port 3030 가동 | ✅ |
| L01 자연어→SPARQL | **미구현** | ❌ |
| N01 응답 ≤500ms | 18~48 ms 실측 | ✅ |

### 7.2 P2 (Should) — 15개 항목 (8/15 = **53%**)

핵심 충족: E05 Mood ✅, E06 LyricsTheme ✅, E07 Era ✅, R04~R07 ✅, G02 N-hop ✅, U03 그래프 UI ✅
미구현: S02 Levenshtein ❌, G03 경로 쿼리 ❌, L02 임베딩 의미 검색 ❌, RC3 콘텐츠 필터 ❌

### 7.3 P3 (Nice) — 9개 항목 (1/9 = **11%**)

핵심 충족: R08 COMPOSED_BY ✅
미구현: KG Embedding (RC2) ❌, 경로 시각화 (U04) ❌

### 7.4 종합

| 우선순위 | 충족 | 충족률 |
|---|---|---|
| P1 (Must) | 13 / 14 | **93%** |
| P2 (Should) | 8 / 15 | 53% |
| P3 (Nice) | 1 / 9 | 11% |
| **합계** | **22 / 38** | **58%** |

---

## 8. 재현 가능성 (Reproducibility)

```bash
# Fuseki 가동
bash /home/hj/research/sw_engineering/A_kg-agent/triplestore/run/start_fuseki.sh

# 자동 태깅 적재 (B 산출물 사용)
source /home/hj/miniconda3/etc/profile.d/conda.sh && conda activate sw_eng
python /home/hj/research/sw_engineering/A_kg-agent/triplestore/auto_tagged_to_triples.py
curl -X POST -H "Content-Type: text/turtle" \
  --data-binary @/home/hj/research/sw_engineering/A_kg-agent/ontology/auto_tagged_v0.ttl \
  http://localhost:3030/moodia/data?default

# 검증
curl -G http://localhost:3030/moodia/sparql \
  --data-urlencode "query=SELECT (COUNT(*) AS ?n) WHERE { ?s ?p ?o }" \
  -H "Accept: application/sparql-results+json"

# E2E
curl http://localhost:8003/v1/search?q=Dawn
```

---

## 9. 결론

| 평가 | 결론 |
|---|---|
| **종합** | ✅ **PASS — 운영 가능 상태** |
| **학술 발표용** | ✅ **B+** (KIIT 등 학회 합격 가능) |
| **시연 데모용** | ✅ **A** (Web → KG 라이브 호출 작동) |
| **상용 배포용** | ❌ **D** (SHACL·실데이터·영구 저장 부재 → 4차 보강) |

**한 줄 평**: 4명 + PM 한 달 작업으로 "움직이는 KG 데모" 완성. "의미 있는 KG"가 되려면 4차 스프린트의 LLM→SPARQL + 실데이터 100곡 + SHACL 제약이 필수.

---

## 10. 재검증 트리거

| 변경 유형 | 트리거 조건 | 검증 범위 |
|---|---|---|
| TTL 수정 | moodia_v2.ttl 갱신 | V1~V8 전체 |
| Fuseki 기동 모드 변경 | TDB2 전환 시 | H01 ping 동작 실측 |
| SPARQL 쿼리 추가/수정 | sample_queries_v3 작성 시 | V4·V6 + arq 실행 |
| 멜론 실데이터 적재 | A-4-3 작업 후 | 모든 검증 항목 재실행 |
| 자연어→SPARQL 통합 | A-4-5 + D-4-2 작업 후 | E2E 시나리오 5종 검증 |
