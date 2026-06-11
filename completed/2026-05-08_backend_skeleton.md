# [완료 보고] 3차 스프린트 P1 — FastAPI 백엔드 스켈레톤

- 에이전트: D_backend
- 일자: 2026-05-08
- 관련 백로그/스프린트: P1, Sprint #3

---

## 무엇을 했는가

- `api/main.py`: FastAPI 앱 엔트리포인트, CORS 미들웨어, `/v1` prefix 라우터 등록, `/healthz` 헬스체크
- `api/config.py`: pydantic-settings 기반 환경변수 설정 (JWT_SECRET, REDIS_URL, SPARQL_ENDPOINT, DATABASE_URL, ML_SERVICE_URL 등)
- `api/deps.py`: JWT 인증 의존성 `get_current_user`, `get_current_admin`
- `api/routers/` (7개): auth, search, autocomplete, explore, songs, playlists, favorites
- `api/schemas/` (3개): auth.py (SignupRequest/LoginRequest/TokenPair), search.py (SearchQuery/SearchResult/AutocompleteResult), song.py (Song/Artist/Album/GraphNode/GraphEdge/Playlist)
- `auth/jwt.py`: `create_access_token`(15분), `create_refresh_token`(7일), `verify_token`
- `auth/hash.py`: bcrypt cost 12 기반 `hash_password`, `verify_password` (passlib)
- `auth/lockout.py`: Redis 카운터 기반 5회 실패 → 10분 잠금 placeholder
- `integration/kg/sparql_client.py`: A의 SPARQL 엔드포인트 클라이언트 (파라미터 바인딩, 1-hop/N-hop/자동완성 헬퍼)
- `integration/cache.py`: `@cache_result(ttl=300)` Redis 캐시 데코레이터 placeholder
- `integration/ml/client.py`: B의 감정 분류·임베딩 검색 httpx 클라이언트 placeholder
- `requirements.txt`, `Dockerfile`, `.env.example`, `README.md`, `api/openapi.md`

---

## 왜 했는가 (목적/근거)

- 3차 스프린트 P1 목표: C 프론트엔드가 즉시 참조할 수 있는 API 계약(`openapi.md`)과 라우터 스켈레톤 확립
- Product Backlog 비기능 요구사항 반영: 검색 1.5s(95pct), 자동완성 300ms, 그래프 3-hop 3s, Redis TTL 5분, bcrypt cost 12, JWT 15분/7일, 5회 실패 잠금, SPARQL 파라미터 바인딩

---

## 결과/산출물 경로

```
D_backend-agent/
├── api/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── deps.py
│   ├── openapi.md                  ← C와의 단일 API 계약
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── search.py
│   │   ├── autocomplete.py
│   │   ├── explore.py
│   │   ├── songs.py
│   │   ├── playlists.py
│   │   └── favorites.py
│   └── schemas/
│       ├── __init__.py
│       ├── auth.py
│       ├── search.py
│       └── song.py
├── auth/
│   ├── __init__.py
│   ├── jwt.py
│   ├── hash.py
│   └── lockout.py
├── integration/
│   ├── __init__.py
│   ├── cache.py
│   ├── kg/
│   │   ├── __init__.py
│   │   └── sparql_client.py
│   └── ml/
│       ├── __init__.py
│       └── client.py
├── requirements.txt
├── Dockerfile
├── .env.example
├── README.md
└── completed/
    └── 2026-05-08_backend_skeleton.md
```

---

## 정의된 엔드포인트 목록

| 메서드 | 경로 | 인증 | 설명 |
|--------|------|------|------|
| POST | /v1/auth/signup | 불필요 | 회원가입 |
| POST | /v1/auth/login | 불필요 | 로그인 (JWT 발급) |
| POST | /v1/auth/logout | Bearer | 로그아웃 |
| POST | /v1/auth/refresh | 불필요 | 토큰 갱신 |
| GET | /v1/search | Bearer | 키워드·다중 필터 검색 |
| GET | /v1/autocomplete | Bearer | 자동완성 (≤300ms 목표) |
| GET | /v1/explore/{node_id} | Bearer | N-hop 그래프 탐색 (3-hop 3s 목표) |
| GET | /v1/songs/{song_id} | Bearer | 곡 상세 조회 |
| POST | /v1/songs | Bearer(admin) | 곡 등록 (관리자) |
| GET | /v1/playlists | Bearer | 내 플레이리스트 목록 |
| POST | /v1/playlists | Bearer | 플레이리스트 생성 |
| GET | /v1/playlists/{id} | Bearer | 플레이리스트 상세 |
| PUT | /v1/playlists/{id} | Bearer | 플레이리스트 수정 |
| DELETE | /v1/playlists/{id} | Bearer | 플레이리스트 삭제 |
| POST | /v1/playlists/{id}/songs | Bearer | 플레이리스트에 곡 추가 |
| DELETE | /v1/playlists/{id}/songs/{song_id} | Bearer | 플레이리스트에서 곡 제거 |
| GET | /v1/favorites | Bearer | 즐겨찾기 목록 |
| POST | /v1/favorites/{song_id} | Bearer | 즐겨찾기 추가 |
| DELETE | /v1/favorites/{song_id} | Bearer | 즐겨찾기 제거 |
| GET | /healthz | 불필요 | 헬스체크 |

---

## 다음 작업 / 의존 관계

- **C 프론트엔드에 인계**: `api/openapi.md` 기준으로 `api_client.dart` 작성 요청 (PM 경유)
- **A 에이전트에 확인 요청**: SPARQL 엔드포인트 URL 및 네임스페이스 prefix 최종 확정 (`integration/kg/sparql_client.py` 상단 `_PREFIXES` 갱신 필요)
- **B 에이전트에 확인 요청**: ML 추론 서버 REST 인터페이스 스펙 (`integration/ml/client.py` 엔드포인트 교체 필요)
- **4차 스프린트 예정**: Redis 실제 연결, PostgreSQL DB 모델·마이그레이션, 라우터 실제 로직 구현, 테스트 코드 작성
