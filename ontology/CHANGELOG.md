# Moodia 온톨로지 변경 이력 (CHANGELOG)

> 파일: `ontology/moodia_v{N}.ttl` | 담당: A_kg-agent

---

## [v1.0.0] — 2026-05-08 (초기 릴리즈)

### 추가
- **7개 클래스 정의** (OWL 2 `owl:Class`):
  - E01 `ms:Song` — 노래 트랙 (title, lyric, rank, year, month, likeCount, bpm, isOST, releasedDate)
  - E02 `ms:Artist` — 아티스트/그룹 (name, nationality, debutYear, agency)
  - E03 `ms:Album` — 앨범
  - E04 `ms:Genre` — 장르 (SKOS 계층 연동)
  - E05 `ms:Mood` — 감정 분위기 (행복, 슬픔, 에너지, 평온, 로맨틱, 우울)
  - E06 `ms:LyricsTheme` — 가사 주제
  - E07 `ms:Era` — 시대 분류 (80s~2020s)

- **8개 객체 속성 정의** (`owl:ObjectProperty`):
  - R01 `ms:performedBy` — Song → Artist
  - R02 `ms:inAlbum` — Song → Album
  - R03 `ms:hasGenre` — Song/Artist → Genre
  - R04 `ms:similarTo` — Song ↔ Song (대칭 속성)
  - R05 `ms:influencedBy` — Artist → Artist
  - R06 `ms:hasMood` — Song → Mood
  - R07 `ms:featuredIn` — Artist → Song
  - R08 `ms:composedBy` — Song → Artist

- **9개 데이터 속성** (Song 중심, UML 클래스 다이어그램 기준):
  - `ms:title`, `ms:lyric`, `ms:releasedDate`, `ms:rank`, `ms:year`, `ms:month`, `ms:likeCount`, `ms:bpm`, `ms:isOST`

- **SKOS 장르 계층 초안**:
  - 최상위 개념: `msd:genre_korean_popular`
  - 하위 장르 7종: kpop, ballad, hiphop, rnb, rock, indie, trot

- **prefix/URI 정책** 확정 (`ontology/prefixes.md` 참조):
  - 온톨로지 스키마: `ms: <http://music-search.org/ontology#>`
  - 데이터 인스턴스: `msd: <http://music-search.org/data/>`

### 파일
- `ontology/moodia_v1.ttl` — OWL 2 + SKOS Turtle 파일
- `ontology/prefixes.md` — URI/prefix 정책 문서

---

## [v1.1.0] — 2026-05-09 (M01 버그픽스 — v2 선적재)

### 추가
- **R09 `ms:hasLyricsTheme`** (Song → LyricsTheme) — E06 클래스 고립 해소 (M01 수정)
- **R10 `ms:hasEra`** (Song → Era) — E07 클래스 고립 해소 (M01 수정)

### 변경
- 위 두 속성은 `moodia_v2.ttl`에 포함되어 배포. `moodia_v1.ttl`은 변경 없이 보존.

### 파일
- `ontology/moodia_v2.ttl` — R09·R10 포함 (v2.0.0의 일부)

---

## [v2.0.0] — 2026-05-09 (NER 기반 신규 클래스 4종 도입)

### 추가

#### 신규 클래스 4종 (NER 기반)
- **E08 `ms:Person`** — 작곡가, 작사가, 피처링, 프로듀서 등 음악 창작 인물. NER PS(인명) 태그 기반.
- **E09 `ms:Agency`** — 소속사, 레이블, 제작 스튜디오. NER OG(기관명) 태그 기반.
- **E10 `ms:Place`** — 가사 속 지명·발매지. NER LC(지명) 태그 기반.
- **E11 `ms:Event`** — 가사 속 역사적 사건·축제 (P3 옵션). NER EV(사건) 태그 기반.

#### 신규 ObjectProperty 5종
- **R11 `ms:wroteLyricsBy`** (Song → Person) — 작사가
- **R12 `ms:producedBy`** (Song → Person) — 프로듀서
- **R13 `ms:signedWith`** (Artist → Agency) — 소속사 계약
- **R14 `ms:mentionsPlace`** (Song → Place) — 가사 속 지명
- **R15 `ms:mentionsEvent`** (Song → Event) — 가사 속 사건 (P3)

#### 신규 DataProperty
- `ms:personRole`, `ms:agencyType`, `ms:agencyCountry`, `ms:placeType`, `ms:placeCountry`

### 변경
- **E02 `ms:Artist`** — `rdfs:subClassOf ms:Person` 추가. v1 Artist 인스턴스 호환성 유지.
- **R08 `ms:composedBy`** — range를 `ms:Artist` → `ms:Person`으로 확장. 기존 Artist 인스턴스 그대로 사용 가능 (Artist ⊂ Person).
- **H01 수정** — `fuseki-config-v2.ttl`: `fuseki:no-op` 비표준 endpoint 제거. `/$/ping` 내장 헬스체크 사용.
- **M02 수정** — `sample_queries_v2.sparql` Q2_v2: OPTIONAL → 명시적 필터 (주석·코드 불일치 해소).

### 호환성
- `ms:` / `msd:` URI 네임스페이스 변경 없음. v1 데이터 재적재 없이 v2 트리플 추가 적재 가능.
- `ms:Artist rdfs:subClassOf ms:Person` 선언으로 v1 `composedBy` 트리플 추론 호환.
- v1 SPARQL 쿼리 Q1~Q8 모두 v2 데이터셋에서 그대로 실행 가능.

### 파일
- `ontology/moodia_v2.ttl` — v2 온톨로지 (v1 전체 포함 + 신규 추가)
- `ontology/sample_data_v1.ttl` — v2 신규 클래스 인스턴스 포함 샘플 데이터
- `triplestore/sample_queries_v2.sparql` — Q1~Q13 (기존 8개 + 신규 5개)
- `triplestore/fuseki-config-v2.ttl` — H01 수정 Fuseki 설정
- `triplestore/migrations/v1_to_v2.md` — 마이그레이션 가이드

---

## 예정 변경 (v2.1.0 — 4차 스프린트)

- Song–Sentence–Entity 연결 구조 추가 (B 에이전트 협의 후)
- SKOS 장르 계층 세분화 (서브장르 추가)
- `ms:UserTag` / `ms:taggedBy` 사용자 기여 구조 (D02 반영)
