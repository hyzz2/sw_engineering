# D_backend-agent — Moodia FastAPI 백엔드

Moodia 프로젝트의 백엔드 API 서버. A의 SPARQL 엔드포인트와 B의 ML 모델을 래핑하여 C 프론트엔드에 REST API를 제공한다.

---

## 빠른 시작

```bash
# 1. 의존성 설치
pip install -r requirements.txt

# 2. 환경변수 설정
cp .env.example .env
# .env 파일을 열어 JWT_SECRET 등 필수 값을 채운다

# 3. 개발 서버 실행
uvicorn api.main:app --reload
```

서버가 시작되면:
- API 문서: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- 헬스체크: http://localhost:8000/healthz

---

## Docker 실행

```bash
docker build -t moodia-backend .
docker run -p 8000:8000 --env-file .env moodia-backend
```

---

## 폴더 구조

```
D_backend-agent/
├── api/
│   ├── main.py          # FastAPI 앱 엔트리포인트
│   ├── config.py        # 환경변수 설정 (pydantic-settings)
│   ├── deps.py          # 인증 의존성 (get_current_user)
│   ├── routers/         # 엔드포인트 라우터
│   │   ├── auth.py      # POST /v1/auth/{signup,login,logout,refresh}
│   │   ├── search.py    # GET  /v1/search
│   │   ├── autocomplete.py  # GET /v1/autocomplete
│   │   ├── explore.py   # GET  /v1/explore/{node_id}
│   │   ├── songs.py     # GET  /v1/songs/{id}, POST /v1/songs
│   │   ├── playlists.py # CRUD /v1/playlists
│   │   └── favorites.py # /v1/favorites
│   ├── schemas/
│   │   ├── auth.py      # SignupRequest, LoginRequest, TokenPair
│   │   ├── search.py    # SearchQuery, SearchResult, AutocompleteResult
│   │   └── song.py      # Song, Artist, Album, GraphNode, GraphEdge, Playlist
│   └── openapi.md       # C 프론트엔드와의 API 계약 문서
├── auth/
│   ├── jwt.py           # create_access_token, create_refresh_token, verify_token
│   ├── hash.py          # hash_password, verify_password (bcrypt cost 12)
│   └── lockout.py       # Redis 기반 5회 실패 → 10분 잠금
├── integration/
│   ├── cache.py         # @cache_result(ttl=300) 데코레이터
│   ├── kg/
│   │   └── sparql_client.py  # SPARQL 쿼리 헬퍼 (파라미터 바인딩)
│   └── ml/
│       └── client.py    # B 에이전트 ML 추론 클라이언트
├── requirements.txt
├── Dockerfile
├── .env.example
└── README.md
```

---

## 주요 엔드포인트

| 메서드 | 경로 | 설명 |
|--------|------|------|
| POST | /v1/auth/signup | 회원가입 |
| POST | /v1/auth/login | 로그인 (JWT 발급) |
| POST | /v1/auth/logout | 로그아웃 |
| POST | /v1/auth/refresh | 토큰 갱신 |
| GET | /v1/search | 키워드·필터 검색 |
| GET | /v1/autocomplete | 자동완성 (≤300ms) |
| GET | /v1/explore/{node_id} | N-hop 그래프 탐색 |
| GET | /v1/songs/{id} | 곡 상세 조회 |
| POST | /v1/songs | 곡 등록 (관리자) |
| GET/POST/PUT/DELETE | /v1/playlists | 플레이리스트 CRUD |
| GET/POST/DELETE | /v1/favorites | 즐겨찾기 |
| GET | /healthz | 헬스체크 |

---

## 보안 체크리스트

- bcrypt cost 12 이상 비밀번호 해시
- JWT Access 15분 / Refresh 7일
- 5회 로그인 실패 → 10분 잠금 (Redis)
- SPARQL 파라미터 바인딩 (인젝션 방지)
- JWT_SECRET 환경변수 필수 (하드코딩 금지)
