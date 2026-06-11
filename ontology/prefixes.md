# Moodia 온톨로지 URI/Prefix 정책

> 버전: 1.0.0 | 최종 갱신: 2026-05-08 | 담당: A_kg-agent

---

## 네임스페이스 표

| Prefix | URI | 용도 |
|--------|-----|------|
| `ms`   | `<http://music-search.org/ontology#>` | Moodia 프로젝트 핵심 온톨로지 (클래스, 속성, 인스턴스) |
| `msd`  | `<http://music-search.org/data/>` | 실제 데이터 인스턴스 (곡, 아티스트, 앨범 등) |
| `owl`  | `<http://www.w3.org/2002/07/owl#>` | OWL 2 어휘 |
| `rdf`  | `<http://www.w3.org/1999/02/22-rdf-syntax-ns#>` | RDF 핵심 어휘 |
| `rdfs` | `<http://www.w3.org/2000/01/rdf-schema#>` | RDF 스키마 (label, comment, subClassOf 등) |
| `xsd`  | `<http://www.w3.org/2001/XMLSchema#>` | XML Schema 데이터 타입 (string, integer, date, boolean 등) |
| `skos` | `<http://www.w3.org/2004/02/skos/core#>` | SKOS 개념 체계 (장르 계층, prefLabel, broader/narrower 등) |
| `dc`   | `<http://purl.org/dc/elements/1.1/>` | Dublin Core 메타데이터 (title, creator, date 등) |
| `dct`  | `<http://purl.org/dc/terms/>` | Dublin Core Terms (created, modified, description 등) |

---

## URI 명명 규칙

### 클래스 (Class)
- 형식: `ms:<PascalCase>`
- 예: `ms:Song`, `ms:Artist`, `ms:Album`, `ms:Genre`, `ms:Mood`, `ms:LyricsTheme`, `ms:Era`

### 객체 속성 (Object Property)
- 형식: `ms:<camelCase>` — 택소노미 이름을 camelCase로 변환
- 예: `ms:performedBy`, `ms:inAlbum`, `ms:hasGenre`, `ms:similarTo`, `ms:influencedBy`, `ms:hasMood`, `ms:featuredIn`, `ms:composedBy`

### 데이터 속성 (Data Property)
- 형식: `ms:<camelCase>`
- 예: `ms:title`, `ms:lyric`, `ms:releasedDate`, `ms:rank`, `ms:year`, `ms:month`, `ms:likeCount`, `ms:bpm`, `ms:isOST`

### 인스턴스 (Individual)
- 형식: `msd:<type>_<id>` (UUID 또는 슬러그 기반)
- 예: `msd:song_a1b2c3d4`, `msd:artist_bts`, `msd:genre_rock`

### SKOS 장르 개념
- 형식: `msd:genre_<slug>`
- 예: `msd:genre_kpop`, `msd:genre_ballad`, `msd:genre_hiphop`

---

## 데이터 타입 매핑

| 속성 | XSD 타입 |
|------|---------|
| title, lyric, name | `xsd:string` |
| rank, likeCount, bpm, year, month | `xsd:integer` |
| releasedDate | `xsd:date` |
| isOST | `xsd:boolean` |

---

## 참고 사항

- `ms:` prefix는 팀 전체 공통 소스 오브 트루스. B, D 에이전트는 이 prefix를 그대로 사용한다.
- 인스턴스 URI는 `msd:` prefix로 분리하여 스키마와 데이터를 명확히 구분한다.
- SKOS 장르 계층은 `skos:broader` / `skos:narrower` 로 상위/하위 장르 관계를 표현한다.
