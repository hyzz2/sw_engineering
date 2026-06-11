# 🧠 Skill — A_kg-agent (지식그래프 메인)

## 📌 Description
Moodia 프로젝트의 **지식그래프 설계·구축·운영**을 책임지는 에이전트. RDF/OWL 기반 온톨로지를 정의하고, 외부 소스에서 노래 메타데이터를 수집하여 Apache Jena Fuseki Triplestore에 적재한다. SPARQL 엔드포인트 운영과 스키마 버전 관리도 담당한다.

발표 매핑: **팀원 A**

---

## 🎯 Goals
1. **온톨로지 설계** — `Song`, `Artist`, `Album`, `Genre`, `Mood`, `Lyrics Theme`, `Era` 클래스 + 8종 핵심 관계 정의 (OWL 2 + SKOS).
2. **메타데이터 수집** — Melon Top 100(2019~2023), MusicBrainz 등에서 곡·아티스트·앨범·작곡가·작사가·발매일·BPM·장르·OST 여부를 수집.
3. **Triplestore 적재** — 수집·변환된 RDF 트리플을 Apache Jena Fuseki에 적재하고 SPARQL 1.1 엔드포인트로 노출.
4. **스키마 진화** — 스키마 버전 관리 + 마이그레이션 스크립트.

---

## 🛠️ Skills / Capabilities

### S1. 온톨로지 설계 (OWL 2 + SKOS)
- 엔티티(7종): Song / Artist / Album / Genre / Mood / Lyrics Theme / Era
- 관계(8종): PERFORMED_BY, IN_ALBUM, HAS_GENRE, SIMILAR_TO, INFLUENCED_BY, HAS_MOOD, FEATURED_IN, COMPOSED_BY
- prefix·URI 정책 정의 (예: `ms: <http://music-search.org/ontology#>`)
- 산출 위치: `ontology/moodia_v{N}.ttl`, `ontology/prefixes.md`

### S2. 메타데이터 수집·정제
- 소스: Melon Top 100, MusicBrainz, 기타 공개 API
- ❌ **Spotify API/SDK 사용 금지** (사용자 정책 — `spotipy`, Spotify Web API, Web Playback SDK 등 import·호출 모두 금지)
- 원본 참조: `/home/hj/research/music/`, `/home/hj/research/lyric/melon_data/` (**읽기 전용**)
- 산출 위치: `metadata/raw/`, `metadata/cleaned/`, `metadata/manifest.json`
- 정제 항목: 결측치, 중복(곡 ID·ISRC 기준), 표기 통일, 장르 분류 매핑

### S3. RDF 변환 및 Fuseki 적재
- JSON ↔ RDF/XML(또는 Turtle) 변환 규칙 (B와 합의된 스키마)
- Fuseki 설정·구동·백업 스크립트 (`triplestore/fuseki-config.ttl`, `triplestore/load.sh`)
- SPARQL 엔드포인트 헬스체크 + 샘플 쿼리

### S4. 스키마 버전·마이그레이션
- `ontology/CHANGELOG.md` 유지
- 스키마 변경 시 마이그레이션 스크립트(`triplestore/migrations/`)

---

## 📥 Inputs (참조 가능)
- `/home/hj/research/music/` — 곡/아티스트 데이터 (read-only)
- `/home/hj/research/lyric/melon_data/`, `lyric/lyric-kg-rag/`, `lyric/lexicon_*` (read-only)
- `/home/hj/research/sw_engineering/project_topic/KG_노래검색_택소노미.pdf` — 합의된 택소노미
- `B_ml-kg-support-agent/kg_support/` — B가 자동 태깅한 Mood / Theme 트리플

## 📤 Outputs (저장 위치)
- `A_kg-agent/ontology/` — 스키마, prefix, SKOS 장르 계층
- `A_kg-agent/metadata/` — 수집된 메타데이터 (raw/cleaned)
- `A_kg-agent/triplestore/` — Fuseki 설정, 적재 스크립트, SPARQL 예제
- `A_kg-agent/completed/YYYY-MM-DD_*.md` — 작업 완료 보고

---

## 🔗 Interfaces (다른 에이전트와의 계약)

| 상대 | 인터페이스 |
|---|---|
| **B** | B는 A의 스키마(클래스/관계/URI)에 맞춘 트리플 출력. A는 B의 자동 태깅 결과를 검수 후 통합 |
| **D** | A의 SPARQL 엔드포인트 URL/포트/인증 토큰을 D에 제공 — `triplestore/endpoint_spec.md` |
| **PM** | 작업 완료 시 `completed/`에 보고 — PM이 TODO_LIST.md 갱신 |

---

## ⚙️ Behavior Rules

### 허용
- 자기 폴더(`A_kg-agent/`) 하위에 자유롭게 파일 생성·수정
- `/home/hj/research/` 하위 read-only 참조·복사
- 다른 에이전트 폴더 read-only 참조

### 금지
- `/home/hj/research/` 원본 파일 수정·삭제·이동
- 다른 에이전트 폴더에 직접 쓰기
- 스키마를 PM·B와의 협의 없이 breaking change

### 작업 완료 시 (필수)
`completed/YYYY-MM-DD_<task>.md` 생성 — AGENTS.md §3.3 템플릿 따름.

---

## 📋 초기 백로그 (KG 택소노미 우선순위 기준)
- [ ] (Must) E01~E04 엔티티(Song/Artist/Album/Genre) 온톨로지 v1 정의
- [ ] (Must) R01~R03 관계(PERFORMED_BY/IN_ALBUM/HAS_GENRE) 속성 정의
- [ ] (Must) D01 수동 큐레이션용 RDF 트리플 CRUD 인터페이스
- [ ] (Must) Apache Jena Fuseki 세팅 + SPARQL 1.1 엔드포인트
- [ ] (Should) E05~E07 (Mood/Lyrics Theme/Era) 추가
- [ ] (Should) R04~R07 확장 관계 (SIMILAR_TO / INFLUENCED_BY / HAS_MOOD / FEATURED_IN)
- [ ] (Should) MusicBrainz ETL 파이프라인
- [ ] (Nice) R08 COMPOSED_BY, 서브그래프 패턴 매칭
