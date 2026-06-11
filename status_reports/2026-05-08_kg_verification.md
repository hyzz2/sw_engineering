# Moodia KG 검증 보고서

> **작성**: Verifier (독립 평가 레인)
> **대상**: `A_kg-agent/ontology/moodia_v1.ttl` + 관련 문서
> **일자**: 2026-05-08
> **검증 방식**: 정적 분석 (파일 전체 읽기 + 수동 파싱) + 구조적 교차검증
> **참고**: Bash 실행 권한이 거부되어 `riot --validate` / `arq` 실행 불가. 대신 397줄 TTL 전체와 샘플 쿼리 206줄을 직접 파싱하여 검증함. `riot` 실행 결과는 재검증 트리거 조건으로 명시.

---

## 1. 종합 평가

**Pass with minor issues** — 핵심 골격(E01~E07, R01~R08)은 완전하며 OWL 2 + SKOS 구조는 건전하다. 그러나 E06·E07 연결 속성 미정의(Medium), R03 domain 미선언(Low), Fuseki ping 엔드포인트 비표준 operation(High), Q2 SPARQL 의미 버그(Medium) 등 총 4개 이슈가 존재한다. Critical 이슈는 없음.

---

## 2. 검증 요약 표

| # | 검증 항목 | 결과 | 증거 (발췌) |
|---|-----------|------|-------------|
| 1 | Turtle 문법 (정적 파싱) | PASS | 397줄 전체 파싱 — 미종결 triple 없음, prefix 선언 9개 완전 |
| 2 | Prefix 일관성 (prefixes.md ↔ ttl) | PASS (경미 이슈) | 9개 prefix 완전 일치; `dc:` TTL에 선언되나 본문 미사용 |
| 3 | 클래스 7종 정의 (E01~E07) | PASS | `ms:Song` `ms:Artist` `ms:Album` `ms:Genre` `ms:Mood` `ms:LyricsTheme` `ms:Era` 전부 `owl:Class`로 정의 |
| 4 | 관계 8종 정의 (R01~R08) | PASS | `performedBy` `inAlbum` `hasGenre` `similarTo` `influencedBy` `hasMood` `featuredIn` `composedBy` 전부 `owl:ObjectProperty`로 정의 |
| 5 | domain·range 명시 | PARTIAL | R03(`hasGenre`) domain 미선언; `ms:name` domain 미선언 (의도적이나 문서화 없음) |
| 6 | E06·E07 연결 속성 존재 | FAIL | `ms:hasLyricsTheme`, `ms:hasEra` 속성이 TTL에 없음 — CHANGELOG에 v1.1.0 예정으로 명시 |
| 7 | inverseOf 선언 | PARTIAL | `ms:similarTo` 대칭 선언 ✓; `ms:performedBy` ↔ inverse 미선언, `ms:featuredIn` 역방향 미선언 |
| 8 | SPARQL prefix 교차검증 (Q1~Q8) | PASS | 8개 쿼리 사용 prefix 모두 TTL에 정의됨 |
| 9 | SPARQL 문법 적합성 (정적) | PASS (1건 의미 버그) | Q1~Q8 문법 이상 없음; Q2 의미 버그 별도 기술 |
| 10 | Fuseki 설정 적합성 | PARTIAL | `fuseki:no-op` 비표준 operation — Fuseki 5.4.0에서 미인식 가능성 HIGH |
| 11 | URI 설계 일관성 | PASS | PascalCase 클래스, lowerCamelCase 속성, `msd:type_slug` 인스턴스 — 전체 일관 |
| 12 | D01/D02/D03 반영 | PARTIAL | D01(수동 큐레이션) ✓, D03(NLP 자동태깅) 클래스 ✓; D02(사용자 기여) 온톨로지 반영 없음 |
| 13 | 발표·시각화 구조 적합성 | PASS | 클래스-속성 계층이 Protégé/WebVOWL 렌더링에 적합한 표준 OWL 2 구조 |
| 14 | v2 확장 호환성 | PASS | 네임스페이스 분리(`ms:`/`msd:`) + SKOS 계층 구조로 breaking change 없이 확장 가능 |

---

## 3. 발견된 이슈 (severity별)

### High

#### H01 — Fuseki `fuseki:no-op` 비표준 operation (fuseki-config.ttl L70)

```turtle
fuseki:endpoint [
    fuseki:operation fuseki:no-op ;
    fuseki:name "ping" ;            # → /moodia/ping
] .
```

Apache Jena Fuseki 5.4.0의 공식 operation 어휘는 `fuseki:query`, `fuseki:update`, `fuseki:gsp-r`, `fuseki:gsp-rw`이다. `fuseki:no-op`은 공식 문서에 없는 값이며, 서버 기동 시 해당 endpoint가 무시되거나 오류를 유발할 수 있다. endpoint_spec.md §8에서는 `/moodia/ping`이 아닌 `/$/ping` (Fuseki 내장 ping)을 헬스체크 URL로 안내하고 있어 설정과 명세 간 불일치도 존재한다.

**권장 수정**: ping 엔드포인트 블록 전체를 제거하고 endpoint_spec.md §8의 `/$/ping`을 표준 헬스체크로 사용.

---

### Medium

#### M01 — E06(`LyricsTheme`)·E07(`Era`) 연결 ObjectProperty 미정의

클래스 `ms:LyricsTheme`과 `ms:Era`가 정의되어 있으나 이를 Song에 연결하는 속성이 없다.

- `ms:hasLyricsTheme` (Song → LyricsTheme) — 미정의
- `ms:hasEra` (Song → Era) — 미정의

CHANGELOG v1.1.0 예정 항목으로 명시되어 있으나, 현재 상태에서는 두 클래스가 고립(isolated)되어 있어 SPARQL 쿼리로 도달 불가능하다. 샘플 쿼리 8종 중 LyricsTheme·Era를 활용하는 쿼리가 하나도 없는 것도 이 미완성을 방증한다.

**권장 수정**: v1.1.0 이전이라도 속성 stub (domain·range만 선언, 코멘트 `# v1.1.0에서 인스턴스 데이터 추가 예정`)을 TTL에 삽입.

#### M02 — Q2 SPARQL 의미 버그: OPTIONAL이 필터 역할을 못 함

```sparql
# 선택: 슬픈 분위기 필터
OPTIONAL {
    ?song ms:hasMood msd:mood_sad .
}
```

OPTIONAL 블록 내 패턴은 필터가 아니라 선택적 조인이다. 슬프지 않은 곡도 결과에 포함된다. 주석("슬픈 분위기 필터")이 코드 의도와 불일치한다. D 백엔드가 이 쿼리를 그대로 사용하면 의도치 않은 결과를 반환한다.

**권장 수정**:
```sparql
# 슬픈 분위기만 포함하려면
?song ms:hasMood msd:mood_sad .
# 또는 슬픔 여부를 결과에 포함시키되 필터링도 원한다면
?song ms:hasMood msd:mood_sad .
```
또는 주석을 "슬픔 분위기 여부를 선택적으로 조회 (필터 아님)"으로 수정.

---

### Low

#### L01 — R03 `ms:hasGenre` domain 미선언

```turtle
ms:hasGenre
    a owl:ObjectProperty ;
    rdfs:range ms:Genre .
    # rdfs:domain 없음
```

주석에는 "Song/Artist → Genre"라고 명시되어 있으나 `rdfs:domain`이 선언되지 않았다. OWL 2 추론기 관점에서는 domain 미선언이 허용되지만, 문서와 코드 간 불일치이며 SPARQL 자동 완성·IDE 지원이 약해진다.

**권장 수정**: `owl:unionOf` 대신 domain 선언을 생략한 채 주석만 명확히 하거나, 필요 시 `schema:domainIncludes`를 사용.

#### L02 — `ms:name` domain 미선언

```turtle
ms:name
    a owl:DatatypeProperty ;
    rdfs:comment "아티스트 또는 앨범 이름."@ko ;
    rdfs:range xsd:string .
    # rdfs:domain 없음
```

의도적으로 Artist·Album 공용으로 설계되었으나 문서화가 없다. L01과 동일한 처방.

#### L03 — `dc:` prefix 선언 후 미사용

TTL 1행에 `@prefix dc: <http://purl.org/dc/elements/1.1/> .`가 선언되었으나 본문에서 사용되지 않는다. `dct:created`, `dct:creator`만 사용됨. `riot --validate`는 경고를 출력할 수 있다.

**권장 수정**: `dc:` prefix 선언 제거.

#### L04 — `tdb2:` prefix 선언 후 주석에만 사용 (fuseki-config.ttl)

운영 TDB2 블록이 주석 처리되어 있으나 `@prefix tdb2:` 선언은 활성 상태다. 파서에 따라 경고 가능.

#### L05 — D02(사용자 기여) 온톨로지 반영 없음

택소노미 §3.1.3 D02(사용자 기여: 플레이리스트 태그, 좋아요, 수동 보정)를 위한 클래스나 속성이 없다. `ms:likeCount`는 데이터 속성으로 있으나 사용자 기여 추적 구조(예: `ms:UserTag`, `ms:taggedBy`)는 전무하다. v1에서는 허용 범위이나 v2 설계 시 이를 고려해야 한다.

---

## 4. 택소노미 충족도 매트릭스

### 엔티티 (E01~E07)

| ID | 클래스 | 정의 | 인스턴스 Placeholder | 연결 속성 |
|----|--------|------|----------------------|-----------|
| E01 | `ms:Song` | VERIFIED | 없음 (데이터 미적재) | R01,R02,R03,R04,R06,R08 통해 연결 |
| E02 | `ms:Artist` | VERIFIED | 없음 | R01,R05,R07,R08 통해 연결 |
| E03 | `ms:Album` | VERIFIED | 없음 | R02 통해 연결 |
| E04 | `ms:Genre` | VERIFIED | 8개 SKOS Concept ✓ | R03 통해 연결 |
| E05 | `ms:Mood` | VERIFIED | 6개 인스턴스 ✓ | R06 통해 연결 |
| E06 | `ms:LyricsTheme` | VERIFIED (클래스) | 없음 | **연결 속성 없음** — MISSING |
| E07 | `ms:Era` | VERIFIED (클래스) | 5개 인스턴스 ✓ | **연결 속성 없음** — MISSING |

### 관계 (R01~R08)

| ID | 속성 | domain | range | 특성 | 상태 |
|----|------|--------|-------|------|------|
| R01 | `ms:performedBy` | Song | Artist | — | VERIFIED |
| R02 | `ms:inAlbum` | Song | Album | — | VERIFIED |
| R03 | `ms:hasGenre` | **미선언** | Genre | — | PARTIAL |
| R04 | `ms:similarTo` | Song | Song | SymmetricProperty | VERIFIED |
| R05 | `ms:influencedBy` | Artist | Artist | — | VERIFIED |
| R06 | `ms:hasMood` | Song | Mood | — | VERIFIED |
| R07 | `ms:featuredIn` | Artist | Song | — | VERIFIED |
| R08 | `ms:composedBy` | Song | Artist | — | VERIFIED |

### P1(Must) 항목 반영

| 항목 | 내용 | 반영 | 증거 |
|------|------|------|------|
| P1-E | 7개 핵심 엔티티 정의 | VERIFIED | E01~E07 모두 `owl:Class` |
| P1-R | 8개 핵심 관계 정의 | VERIFIED | R01~R08 모두 `owl:ObjectProperty` |
| P1-S | SPARQL 검색 지원 | VERIFIED | Q1~Q8 8종 쿼리 정의 |
| P1-A | 자동완성 쿼리 | VERIFIED | Q4 STRSTARTS 기반 prefix 매칭 |
| P1-F | 필터/패싯 검색 | VERIFIED | Q3·Q5 복합 필터 |
| P1-G | N-hop 그래프 탐색 | VERIFIED | Q2(2-hop), Q6(N-hop UNION) |

### P2(Should) 항목

| 항목 | 내용 | 반영 |
|------|------|------|
| P2-SKOS | 장르 계층 | PARTIAL — 1단계(broad/narrow) 정의, 서브장르 세분화 미완 |
| P2-inverseOf | 역방향 속성 | MISSING — `ms:performs`, `ms:releases` 등 미선언 |
| P2-LyricsTheme | 가사 주제 연결 | MISSING — `ms:hasLyricsTheme` 미정의 (v1.1.0 예정) |
| P2-Era | 시대 연결 | MISSING — `ms:hasEra` 미정의 (v1.1.0 예정) |

### P3(Nice) 항목

| 항목 | 내용 | 반영 |
|------|------|------|
| P3-BPM | BPM 데이터 속성 | VERIFIED — `ms:bpm xsd:integer` |
| P3-OST | OST 여부 속성 | VERIFIED — `ms:isOST xsd:boolean` |
| P3-UserTag | 사용자 기여 구조 | MISSING — D02 미반영 (v1 허용 범위) |

---

## 5. 권장 개선 사항 (A_kg-agent 다음 작업 제안)

우선순위 순서:

### [우선순위 1 — High] Fuseki ping 엔드포인트 수정

`fuseki-config.ttl`에서 `fuseki:no-op` 블록 제거. endpoint_spec.md §8의 `/$/ping`이 Fuseki 내장 헬스체크이므로 별도 endpoint 설정 불필요.

**예상 공수**: 5분 (3줄 삭제)

### [우선순위 2 — Medium] `ms:hasLyricsTheme` + `ms:hasEra` stub 추가

```turtle
ms:hasLyricsTheme
    a owl:ObjectProperty ;
    rdfs:label "hasLyricsTheme"@en ;
    rdfs:comment "노래의 가사 주제 분류. Song → LyricsTheme. (v1.1.0: 인스턴스 데이터 예정)"@ko ;
    rdfs:domain ms:Song ;
    rdfs:range ms:LyricsTheme .

ms:hasEra
    a owl:ObjectProperty ;
    rdfs:label "hasEra"@en ;
    rdfs:comment "노래가 속한 시대 분류. Song → Era. (v1.1.0: 인스턴스 데이터 예정)"@ko ;
    rdfs:domain ms:Song ;
    rdfs:range ms:Era .
```

이를 추가하면 E06·E07이 그래프에 연결되어 SPARQL로 도달 가능해지고 Q9(시대별 검색) 쿼리 추가가 가능해진다.

**예상 공수**: 15분 (TTL 20줄 추가 + SPARQL 샘플 1~2건 추가)

### [우선순위 3 — Medium] Q2 SPARQL 수정

`OPTIONAL { ?song ms:hasMood msd:mood_sad . }` 블록의 주석을 수정하거나 실제 필터로 변환. D 백엔드와 협의하여 "optional mood filter" vs "mandatory mood filter" 설계 결정 후 반영.

**예상 공수**: 5분

### [우선순위 4 — Low] `dc:` prefix 제거, `ms:hasGenre` domain 명시

```turtle
# TTL 8번 줄 제거
# @prefix dc:   <http://purl.org/dc/elements/1.1/> .

# ms:hasGenre에 코멘트 추가 (또는 schema:domainIncludes 사용)
ms:hasGenre
    ...
    rdfs:comment "Song 또는 Artist에 적용 가능. domain 미선언은 의도적 (다중 도메인)."@ko ;
```

**예상 공수**: 10분

### [우선순위 5 — Low] `riot --validate` 실행 확인

Jena CLI 경로(`/usr/share/jena/bin/riot` 또는 `$JENA_HOME/bin/riot`)로 실제 파서 검증 수행. 특히 `dc:` 미사용 prefix에 대한 경고 여부 확인.

```bash
riot --validate /home/hj/research/sw_engineering/A_kg-agent/ontology/moodia_v1.ttl
```

---

## 6. 재검증 트리거

다음 중 하나가 발생하면 이 보고서를 갱신하고 재검증을 수행한다.

| 변경 유형 | 트리거 조건 | 검증 범위 |
|-----------|-------------|-----------|
| TTL 수정 | moodia_v1.ttl 또는 v2.ttl 갱신 | 항목 1~8 전체 재실행 |
| Fuseki 기동 | `fuseki-server --config=fuseki-config.ttl` 실행 시 | H01 ping 동작 여부 실측 확인 |
| SPARQL 쿼리 추가/수정 | sample_queries.sparql 변경 | 항목 8~9 재검증 + `arq` 실행 |
| B 에이전트 Mood 매핑 합의 완료 | A·B 간 `hasMood` 택소노미 합의 | Mood 인스턴스 6종 ↔ B 라벨 7종 매핑 검증 |
| v1.1.0 릴리즈 | `hasLyricsTheme`, `hasEra` 추가 | M01 해소 여부, E06·E07 연결 확인 |
| Melon 데이터 적재 | 실제 Song/Artist 인스턴스 투입 | Q1~Q8 모두 `arq` 실행 결과 비어 있지 않아야 함 |

---

*보고서 끝 — 다음 버전 moodia_v1.1.0 릴리즈 후 재검증 요청 바람.*
