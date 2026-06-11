# Moodia 온톨로지 마이그레이션 노트: v1.0.0 → v2.0.0

> **작성**: A_kg-agent | **날짜**: 2026-05-09
> **대상**: D 백엔드(FastAPI SPARQL 쿼리), B 자동 태깅 파이프라인

---

## 1. 변경 요약

### 1.1 누적 경로

```
v1.0.0 (2026-05-08)
  └─ v1.1.0 (M01: hasLyricsTheme, hasEra 추가)
       └─ v2.0.0 (2026-05-09, NER 4 신규 클래스 + H01 수정)
```

모든 변경은 **추가(Additive)** 만으로 구성. 기존 v1 트리플·쿼리 하위 호환.

### 1.2 신규 클래스 4종

| ID | URI | NER 태그 | 용도 |
|----|-----|----------|------|
| E08 | `ms:Person` | PS(인명) | 작곡가·작사가·프로듀서·피처링 |
| E09 | `ms:Agency` | OG(기관명) | 소속사·레이블·스튜디오 |
| E10 | `ms:Place` | LC(지명) | 가사 속 지명·발매지 |
| E11 | `ms:Event` | EV(사건) | 가사 속 역사적 사건 (P3) |

### 1.3 신규 ObjectProperty 7종 (v1.1.0 2종 + v2.0.0 5종)

| ID | URI | domain → range | 버전 |
|----|-----|----------------|------|
| R09 | `ms:hasLyricsTheme` | Song → LyricsTheme | v1.1.0 |
| R10 | `ms:hasEra` | Song → Era | v1.1.0 |
| R11 | `ms:wroteLyricsBy` | Song → Person | v2.0.0 |
| R12 | `ms:producedBy` | Song → Person | v2.0.0 |
| R13 | `ms:signedWith` | Artist → Agency | v2.0.0 |
| R14 | `ms:mentionsPlace` | Song → Place | v2.0.0 |
| R15 | `ms:mentionsEvent` | Song → Event | v2.0.0 |

### 1.4 기존 항목 변경

| 항목 | 변경 내용 | 영향 |
|------|-----------|------|
| `ms:Artist` | `rdfs:subClassOf ms:Person` 추가 | Artist 인스턴스가 Person 쿼리에도 매칭됨 |
| `ms:composedBy` (R08) | range: `ms:Artist` → `ms:Person` | 비아티스트 작곡가 표현 가능. 기존 Artist 객체 그대로 유효 |
| `fuseki-config.ttl` | `fuseki:no-op` endpoint 제거 (H01) | `/moodia/ping` 없어짐. `/$/ping` 사용 |

---

## 2. 호환성 보장 근거

### 2.1 v1 데이터 재적재 불필요

v2 온톨로지는 v1 스키마를 **완전 포함**한다. v1에서 적재된 모든 트리플은 v2 데이터셋에서 그대로 유효하며 추론 결과도 동일하다.

```
v1 트리플:
  msd:song_old_radio ms:composedBy msd:artist_echo .

v2 추론:
  ms:Artist rdfs:subClassOf ms:Person
  → msd:artist_echo rdf:type ms:Person (추론)
  → Q9 (composedBy → Person) 쿼리에 msd:artist_echo 결과 포함
```

### 2.2 Fuseki 적재 절차

```bash
# 1. v2 온톨로지 스키마 적재
curl -X POST -H "Content-Type: text/turtle" \
  --data-binary @ontology/moodia_v2.ttl \
  http://localhost:3030/moodia/data?default

# 2. v1 샘플 데이터가 없다면 v1 적재 (선택)
curl -X POST -H "Content-Type: text/turtle" \
  --data-binary @ontology/sample_data_v0.ttl \
  http://localhost:3030/moodia/data?default

# 3. v2 샘플 데이터 추가 적재
curl -X POST -H "Content-Type: text/turtle" \
  --data-binary @ontology/sample_data_v1.ttl \
  http://localhost:3030/moodia/data?default
```

### 2.3 SPARQL 쿼리 호환성

| 쿼리 | v1 데이터셋 | v2 데이터셋 | 비고 |
|------|------------|------------|------|
| Q1~Q8 (v1 원본) | 정상 | 정상 | 변경 없음 |
| Q2_v2 (M02 수정) | `mood_sadness` 있는 곡만 | 동일 | OPTIONAL → 필수 패턴 변경 |
| Q9~Q13 (v2 신규) | 결과 없음 (데이터 미존재) | 정상 | v2 데이터 필요 |

---

## 3. D 백엔드 인계 사항

- **prefix/URI 변동 없음**: `ms:`, `msd:` 네임스페이스 동일. 기존 SPARQL 쿼리 수정 불필요.
- **신규 엔드포인트 활용**: Q9(`composedBy`), Q10(`signedWith`), Q11(`mentionsPlace`), Q12(`hasLyricsTheme`), Q13(`hasEra`) — `triplestore/sample_queries_v2.sparql` 참조.
- **헬스체크 변경**: `/moodia/ping` → `/$/ping` (Fuseki 내장). `fuseki-config-v2.ttl` 배포 후 적용.
- **Q2 수정**: 기존 Q2의 OPTIONAL 슬픔 필터는 D 백엔드에서 `msd:mood_sadness` 직접 패턴 매칭으로 교체 권장.

---

## 4. B 자동 태깅 인계 사항

- **신규 태깅 대상**: `ms:hasLyricsTheme` (R09), `ms:hasEra` (R10), `ms:wroteLyricsBy` (R11), `ms:mentionsPlace` (R14).
- **NER 모델 연동**: B 에이전트의 KLUE-NER 파이프라인에서 PS→`ms:Person`, LC→`ms:Place` 추출 후 `msd:person_*`, `msd:place_*` URI로 민트(mint)하여 Fuseki `/moodia/update`에 INSERT.
- **prefix 확인**: 모든 신규 인스턴스는 `msd:` 네임스페이스 (`http://music-search.org/data/`) 사용. A 에이전트와의 URI 충돌 없이 추가 가능.

---

## 5. 롤백 절차

v2 적재 후 문제가 발생할 경우:

```bash
# 데이터셋 전체 초기화 (in-memory Fuseki 재시작)
# fuseki-server 프로세스 재시작으로 자동 초기화됨

# v1 온톨로지만 재적재
curl -X POST -H "Content-Type: text/turtle" \
  --data-binary @ontology/moodia_v1.ttl \
  http://localhost:3030/moodia/data?default
```

`moodia_v1.ttl`은 변경되지 않으므로 롤백 비용 최소.
