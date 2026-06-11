# Moodia SPARQL 엔드포인트 인터페이스 명세

> 버전: 1.0.0 | 최종 갱신: 2026-05-08 | 담당: A_kg-agent → D_backend-agent 인계

---

## 1. 엔드포인트 URL

| 용도 | URL |
|------|-----|
| SPARQL 쿼리 (SELECT/CONSTRUCT/ASK) | `http://localhost:3030/moodia/query` |
| SPARQL 업데이트 (INSERT/DELETE) | `http://localhost:3030/moodia/update` |
| RDF 데이터 업로드 (Graph Store) | `http://localhost:3030/moodia/data` |
| Fuseki 관리 콘솔 | `http://localhost:3030/` |

> 운영 환경에서는 `localhost` 를 실제 서버 호스트로 교체한다. 포트는 환경변수 `FUSEKI_PORT` (기본값 3030) 로 관리한다.

---

## 2. 인증 방식

### 개발 환경 (Development)
- 인증 없음 (No Auth)
- Fuseki 기본 설정 — 로컬 네트워크 접근만 허용

### 운영 환경 (Production)
- HTTP Bearer Token 방식
- D 백엔드 서버가 내부적으로 토큰을 보관하고 Fuseki 호출 시 헤더에 첨부

```http
Authorization: Bearer <FUSEKI_SERVICE_TOKEN>
```

- 토큰 값은 환경변수 `FUSEKI_SERVICE_TOKEN` 으로 관리 (코드/설정 파일에 하드코딩 금지)
- 토큰 만료: 없음 (서비스 계정 토큰) — 운영 시 주기적 순환 권장

---

## 3. SPARQL 요청 형식

### 3.1 GET 요청 (단순 조회)

```
GET http://localhost:3030/moodia/query?query=<URL-encoded SPARQL>
Accept: application/sparql-results+json
```

### 3.2 POST 요청 (권장 — 긴 쿼리, 파라미터 바인딩)

```http
POST http://localhost:3030/moodia/query
Content-Type: application/x-www-form-urlencoded
Accept: application/sparql-results+json

query=<URL-encoded SPARQL>&default-graph-uri=<optional>
```

---

## 4. 파라미터 바인딩 패턴 (인젝션 방지)

SPARQL은 SQL과 달리 준비된 문(prepared statement)을 지원하지 않는다.
D 백엔드에서 아래 패턴으로 인젝션을 방지한다.

### 4.1 입력값 이스케이프 (Python 예시)

```python
import re

def sanitize_sparql_literal(value: str) -> str:
    """SPARQL 리터럴에 삽입할 문자열을 이스케이프한다."""
    # 따옴표, 백슬래시, 개행 이스케이프
    value = value.replace("\\", "\\\\")
    value = value.replace('"', '\\"')
    value = value.replace("'", "\\'")
    value = value.replace("\n", "\\n")
    value = value.replace("\r", "\\r")
    return value

def sanitize_uri_local_name(value: str) -> str:
    """URI 로컬명에 허용할 문자만 남긴다 (알파벳, 숫자, _, -)."""
    return re.sub(r"[^a-zA-Z0-9_\-]", "", value)
```

### 4.2 쿼리 템플릿 방식 (권장)

```python
QUERY_ARTIST_SONGS = """
PREFIX ms: <http://music-search.org/ontology#>
PREFIX msd: <http://music-search.org/data/>

SELECT ?song ?title WHERE {{
    ?song a ms:Song ;
          ms:performedBy msd:artist_{artist_id} ;
          ms:title ?title .
}}
ORDER BY ?title
LIMIT {limit}
"""

def build_artist_songs_query(artist_id: str, limit: int = 50) -> str:
    safe_id = sanitize_uri_local_name(artist_id)
    safe_limit = max(1, min(int(limit), 200))
    return QUERY_ARTIST_SONGS.format(artist_id=safe_id, limit=safe_limit)
```

### 4.3 금지 패턴

- 사용자 입력을 f-string이나 `.format()` 으로 직접 SPARQL에 삽입하지 않는다.
- URI 슬러그는 `sanitize_uri_local_name()` 통과 후 사용한다.
- 리터럴 검색은 `sanitize_sparql_literal()` 통과 후 따옴표로 감싼다.

---

## 5. 응답 형식

### 5.1 SPARQL JSON Results (기본)

`Accept: application/sparql-results+json`

```json
{
  "head": {
    "vars": ["song", "title"]
  },
  "results": {
    "bindings": [
      {
        "song": {
          "type": "uri",
          "value": "http://music-search.org/data/song_a1b2c3d4"
        },
        "title": {
          "type": "literal",
          "xml:lang": "ko",
          "value": "봄날"
        }
      }
    ]
  }
}
```

### 5.2 기타 지원 형식

| Accept 헤더 | 형식 |
|-------------|------|
| `application/sparql-results+json` | JSON (기본, D 백엔드 사용) |
| `application/sparql-results+xml` | XML |
| `text/csv` | CSV |
| `text/tab-separated-values` | TSV |
| `application/ld+json` | JSON-LD (CONSTRUCT 쿼리 시) |
| `text/turtle` | Turtle (CONSTRUCT 쿼리 시) |

---

## 6. 에러 응답

| HTTP 상태 | 원인 | 대응 |
|-----------|------|------|
| 400 Bad Request | SPARQL 문법 오류 | 쿼리 로그 확인 |
| 401 Unauthorized | 토큰 누락/만료 | 운영 환경 토큰 재발급 |
| 404 Not Found | 데이터셋 미존재 | Fuseki 데이터셋 생성 확인 |
| 500 Internal Server Error | Fuseki 내부 오류 | Fuseki 로그 확인 (`/logs/`) |

---

## 7. 성능 목표 (택소노미 N01 기준)

- 단순 SELECT 쿼리: **500ms 이하**
- N-hop 탐색 쿼리: **2000ms 이하**
- Redis 캐시 히트 시: **50ms 이하** (D 백엔드 캐시 레이어 담당)

---

## 8. 헬스체크

```
GET http://localhost:3030/$/ping
```

응답 200 OK → Fuseki 정상 동작.
D 백엔드 시작 시 이 엔드포인트로 Fuseki 가동 여부를 확인한다.
