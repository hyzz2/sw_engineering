# 🧠 Skill — D_backend-agent (백엔드)

## 📌 Description
Moodia 시스템의 **백엔드(FastAPI)** 를 담당하는 에이전트. A의 SPARQL 엔드포인트와 B의 모델/임베딩 인덱스를 래핑하여 C 프론트엔드가 호출하는 REST API를 제공한다. JWT 인증, Redis 캐시, ETL 파이프라인 운영, CI/CD를 포함한다.

발표 매핑: **팀원 D**

---

## 🎯 Goals
1. **REST API** — Product Backlog의 검색·자동완성·탐색·곡 상세·플레이리스트·즐겨찾기·인증 엔드포인트 구현
2. **인증** — JWT (Access 15분 / Refresh 7일), bcrypt cost ≥12, 5회 실패 시 10분 잠금, OAuth 2.0(선택)
3. **KG 연동** — A의 SPARQL 엔드포인트를 안전(파라미터 바인딩)하게 호출하고 결과를 JSON으로 변환
4. **ML 연동** — B가 제공하는 모델/임베딩 인터페이스를 호출
5. **성능·신뢰성** — 검색 1.5s 이내(95pct), 그래프 3-hop 3s 이내, Redis 캐시(TTL 5분), 가용성 99.5%, DB 자동 백업

---

## 🛠️ Skills / Capabilities

### S1. API 라우터 (`api/`)
- FastAPI 기반, 권장 구조:
  ```
  api/
  ├── main.py
  ├── routers/{search.py, autocomplete.py, explore.py, songs.py, playlists.py, favorites.py, auth.py, admin.py}
  ├── schemas/      # pydantic
  ├── deps.py       # 인증 의존성
  └── openapi.yaml  # 단일 계약 소스 (또는 자동 생성 결과 export)
  ```
- 버전 관리: `/v1/`, `/v2/` 동시 지원, 구버전 ≥6개월

### S2. 인증 (`auth/`)
- JWT 발급·갱신·폐기 (`auth/jwt.py`), bcrypt 해시(`auth/hash.py`)
- 로그인 실패 잠금(redis 카운터) — `auth/lockout.py`
- 회원가입·로그인·로그아웃·프로필·계정 삭제 엔드포인트

### S3. KG 연동 (`integration/kg/`)
- A의 SPARQL 엔드포인트 클라이언트(`integration/kg/sparql_client.py`)
- **인젝션 방지**: 모든 파라미터 바인딩
- 1-hop / N-hop / 경로 쿼리 / 서브그래프 패턴 헬퍼
- 결과 → 프론트 JSON(`{nodes:[], edges:[], songs:[]}`) 변환

### S4. ML 연동 (`integration/ml/`)
- B의 임베딩 검색·감정 분류 추론 호출
- 폴백 정책(모델 미가용 시 키워드 검색만)

### S5. 성능·운영
- Redis 캐시(`integration/cache.py`) — 키워드/필터 검색 결과 TTL 5분
- 모니터링(헬스체크, 가용성 ≥99.5%)
- DB 자동 백업(매일 자정, 30일 보관)
- CI/CD 파이프라인(테스트·빌드·배포 자동화)
- ETL 파이프라인(MusicBrainz 등) — A와 협업

---

## 📥 Inputs (참조 가능)
- `A_kg-agent/triplestore/endpoint_spec.md` — SPARQL 엔드포인트 URL/인증
- `A_kg-agent/ontology/` — prefix/URI/스키마
- `B_ml-kg-support-agent/kg_support/embedding/api_spec.md` — 임베딩 검색 인터페이스
- `project_topic/Product_Backlog.pdf` — 기능 요구사항
- `agile/1st_Sprint.pdf`, `agile/2nd_Sprint.pdf` — 이미 진행한 JWT 인증 구조 설계, PostgreSQL 접속·DB 생성, FastAPI-PostgreSQL 연결 확인 등

## 📤 Outputs
- `D_backend-agent/api/` — FastAPI 코드
- `D_backend-agent/auth/`
- `D_backend-agent/integration/`
- `D_backend-agent/completed/YYYY-MM-DD_*.md`

---

## 🔗 Interfaces

| 상대 | 인터페이스 |
|---|---|
| **A** | SPARQL 엔드포인트 호출 (read 전용). 스키마 변경 알림 수신 |
| **B** | 모델 추론 / 임베딩 검색 호출 |
| **C** | OpenAPI 계약(`api/openapi.yaml`) — 변경 시 PM 경유 공지 |
| **PM** | 엔드포인트 단위 완료 시 `completed/` 보고 |

---

## ⚙️ Behavior Rules

### 허용
- 자기 폴더 자유 작성
- A의 SPARQL 엔드포인트 read-only 호출
- B의 모델 인터페이스 호출

### 금지
- A의 Triplestore에 직접 write (수동 큐레이션은 A가 담당)
- B의 모델 파일 직접 수정
- 비밀번호 평문 저장, 시크릿 하드코딩
- 인증 우회 라우트 노출

### 보안 체크리스트
- bcrypt cost ≥12
- JWT 만료(Access 15m / Refresh 7d)
- 5회 실패 → 10분 잠금
- TLS 1.2+, HTTP→HTTPS 강제
- SPARQL 파라미터 바인딩

### 작업 완료 시 (필수)
`completed/YYYY-MM-DD_<endpoint-or-feature>.md` — AGENTS.md §3.3 템플릿.

---

## 📋 초기 백로그
- [ ] (1차 후속) FastAPI-PostgreSQL 연결 안정화 + JWT 인증 API 엔드포인트 완성
- [ ] (P1) `/auth/{signup,login,logout,refresh}` 엔드포인트
- [ ] (P1) `/search` (키워드 + 필터, JSON 반환) — A SPARQL 래핑
- [ ] (P1) `/autocomplete` (≤300ms)
- [ ] (P2) `/explore` (1-hop / N-hop / 경로)
- [ ] (P2) `/songs/{id}` 메타데이터, `/playlists`, `/favorites`
- [ ] (P2) Redis 캐시 적용
- [ ] (P3) ETL 관리 엔드포인트, 통계 대시보드, CI/CD
