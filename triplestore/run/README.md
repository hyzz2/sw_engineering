# Moodia Fuseki 런타임

## 가동 상태 (2026-05-08 ~ )

| 항목 | 값 |
|---|---|
| Fuseki 버전 | 5.4.0 |
| Java | OpenJDK 17.0.17 |
| 가동 모드 | in-memory (`--mem --update`) |
| 데이터셋 | `/moodia` |
| 포트 | 3030 |
| PID 파일 | `fuseki.pid` |
| 로그 | `logs/fuseki.log` |

## 엔드포인트

| 종류 | URL |
|---|---|
| SPARQL Query | `http://localhost:3030/moodia/sparql` |
| SPARQL Update | `http://localhost:3030/moodia/update` |
| Graph Store (R/W) | `http://localhost:3030/moodia/data` |
| 헬스체크 | `http://localhost:3030/$/ping` |
| 서버 정보 | `http://localhost:3030/$/server` |
| Web UI | `http://localhost:3030/` |

## 가동·중지

```bash
bash start_fuseki.sh   # 가동 + 데이터 자동 적재
bash stop_fuseki.sh    # PID 기반 중지
```

## 적재 데이터 (총 400 트리플)

| 파일 | 트리플 |
|---|---|
| `ontology/moodia_v1.ttl` (스키마) | 253 |
| `ontology/sample_data_v0.ttl` (샘플 인스턴스) | 161 |
| 중복 제거 후 합계 | **400** |

샘플 데이터: 5곡 / 3아티스트 / 3앨범 / 4장르 / 5무드 / 3시대 / 3가사주제

## 검증된 쿼리

`query_results/` 디렉토리에 13개 쿼리 결과 저장:
- `orig_1.json`~`orig_8.json` — `triplestore/sample_queries.sparql`의 8개 쿼리 (구문 valid, 인스턴스 IRI 차이로 빈 결과)
- `sample_1.json`~`sample_5.json` — sample_data_v0.ttl 정합 쿼리 (모두 결과 반환)
- `sample_describe_dawnchaser.ttl` — DESCRIBE 결과 (Turtle)

### 쿼리 예시 (curl)

```bash
# 슬픈 곡 검색
curl -s -G http://localhost:3030/moodia/sparql \
  --data-urlencode 'query=PREFIX ms:<http://music-search.org/ontology#>
                          PREFIX msd:<http://music-search.org/data/>
                          SELECT ?title WHERE {
                            ?s a ms:Song;
                               ms:hasMood msd:mood_sadness;
                               ms:title ?title
                          }' \
  -H "Accept: application/sparql-results+json"
```

## 다음 작업 (A_kg-agent)

verifier 보고서(`pm-agent/status_reports/2026-05-08_kg_verification.md`) 권장사항:

1. **[H01]** `triplestore/fuseki-config.ttl`의 `fuseki:no-op` 비표준 operation 제거 — 현재 `--mem --update` 모드로 우회 가동했으므로 config 사용 시 수정 필요
2. **[M01]** `ms:hasLyricsTheme`, `ms:hasEra` ObjectProperty 정의 추가 → moodia_v1.1.0 으로 등록
3. **[M02]** `sample_queries.sparql`의 Q2 OPTIONAL 의미 버그 수정
4. **샘플 정합성** — `sample_queries.sparql`이 `msd:artist_bts`, `mood_sad`, `ms:year` 등 미적재 IRI를 참조하므로 실측 검증용으로는 `sample_*.json`의 5개 쿼리를 표준 베이스로 사용
