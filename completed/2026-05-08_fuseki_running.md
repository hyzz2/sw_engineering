# [완료 보고] Apache Jena Fuseki 실제 가동 + 샘플 데이터 적재 + SPARQL 쿼리 검증

- 에이전트: A_kg-agent (parent context — sub-agent 권한 이슈로 부모가 직접 수행)
- 일자: 2026-05-08 (가동 시작)
- 관련 백로그: 3차 스프린트 P1 — "Apache Jena Fuseki 세팅 + SPARQL 1.1 엔드포인트"

## 무엇을 했는가

1. **Fuseki 5.4.0 실제 가동** — `/opt/apache-jena-fuseki-5.4.0/fuseki-server` 사용
   - 모드: `--port 3030 --mem --update /moodia` (in-memory, writable dataset)
   - PID: `triplestore/run/fuseki.pid`, 로그: `triplestore/run/logs/fuseki.log`
   - 헬스체크 200 OK 확인 (`/$/ping`)
2. **데이터 적재 (HTTP POST `/moodia/data?default`)**
   - `ontology/moodia_v1.ttl` (스키마) → 253 트리플
   - `ontology/sample_data_v0.ttl` (신규 작성, 샘플 인스턴스) → 161 트리플
   - 중복 제거 후 총 **400 트리플**
3. **샘플 인스턴스 데이터 작성** — `ontology/sample_data_v0.ttl`
   - 5곡 (Dawn Chaser, Fading Letter, Neon Dream, Storm Inside, Old Radio)
   - 3아티스트 (Aurora, Nova, Echo)
   - 3앨범 + 4장르(Pop/Ballad/Rock/K-Pop) + 5무드 + 3시대 + 3가사주제
   - R01~R08 관계 모두 최소 1회 등장
   - 모든 인물·곡명은 가상 (저작권 회피)
4. **SPARQL 쿼리 13종 실행·결과 저장** (`triplestore/run/query_results/`)
   - 원본 8개 쿼리(`orig_1.json`~`orig_8.json`): 모두 문법 valid, HTTP 200, **결과 0행** — 원본이 `msd:artist_bts`, `mood_sad`, `ms:year` 등 다른 명명을 가정한 탓
   - Q8 DESCRIBE는 Turtle 반환 형식이라 JSON 파싱 실패는 정상 — `sample_describe_dawnchaser.ttl`로 별도 저장하여 의미 결과 확인 (Dawn Chaser의 모든 속성 반환)
   - 정합 쿼리 5개(`sample_1.json`~`sample_5.json`): 모두 의미 있는 결과 반환
     - S1: Aurora의 곡 2개
     - S2: 슬픈 곡 2개 (Fading Letter, Old Radio)
     - S3: 록 곡 1개 (Storm Inside)
     - S4: Nova가 영향받은 아티스트(Echo)의 곡 1개 (Old Radio)
     - S5: 곡 5 / 아티스트 3 (집계 검증)
5. **재가동 스크립트 작성** — `triplestore/run/{start,stop}_fuseki.sh`
6. **README** — `triplestore/run/README.md` (운영 가이드)

## 왜 했는가

- 사용자 요청: "A Fuseki 실제 가동 진행해."
- D 백엔드 에이전트가 SPARQL 엔드포인트를 호출할 수 있도록 실제 가동된 URL 제공
- KG 검증(verifier)에서 누락된 `riot --validate` / `arq` 실행 부분을 HTTP 적재로 우회 검증
- 샘플 데이터 없이는 KG가 "잘 구축됐는지" 의미 검증 불가능 — 5곡 mini dataset 추가

## 결과/산출물 경로

| 분류 | 경로 |
|---|---|
| 새 인스턴스 데이터 | `A_kg-agent/ontology/sample_data_v0.ttl` |
| 가동 스크립트 | `A_kg-agent/triplestore/run/start_fuseki.sh`, `stop_fuseki.sh` |
| 운영 가이드 | `A_kg-agent/triplestore/run/README.md` |
| 쿼리 결과 (13종) | `A_kg-agent/triplestore/run/query_results/` |
| 로그 | `A_kg-agent/triplestore/run/logs/fuseki.log` |
| PID | `A_kg-agent/triplestore/run/fuseki.pid` |

### 라이브 엔드포인트 (D 백엔드용)
- SPARQL Query: `http://localhost:3030/moodia/sparql`
- SPARQL Update: `http://localhost:3030/moodia/update`
- Data POST/GET: `http://localhost:3030/moodia/data`
- Web UI: `http://localhost:3030/`

## 다음 작업 / 의존 관계

### A_kg-agent 후속 (우선순위 P1)
1. verifier 권장사항 [H01]: `fuseki-config.ttl`의 `fuseki:no-op` 제거 후 config 모드 가동 검증
2. verifier 권장사항 [M01]: `ms:hasLyricsTheme`, `ms:hasEra` 정의 추가 → moodia_v1.1.0
3. `sample_queries.sparql` 수정 — `msd:artist_bts` 등을 sample_data와 일치 (또는 실데이터 적재 후 검증)
4. NER 보고서(`ontology/ner_taxonomy_research.md`)의 §5 권장 4개 신규 클래스 도입 → moodia_v2.0.0

### D 백엔드 인계
- `D_backend-agent/integration/kg/sparql_client.py` 의 `SPARQL_ENDPOINT` 환경변수를 `http://localhost:3030/moodia/sparql`로 설정해 즉시 호출 가능
- 파라미터 바인딩 강제 — 실제 구현 시 `RDFLib` 또는 `SPARQLWrapper` 권장

### PM 인계
- TODO_LIST.md의 "[A] Apache Jena Fuseki 세팅" 항목 ✅ 완료 표기 + 실데이터 적재(별도) 항목 신설
- in-memory 모드는 재시작 시 데이터 휘발 — 운영 시 TDB2 모드로 전환 필요
