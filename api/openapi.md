# Moodia API 계약 (D ↔ C 단일 계약)

> **대상**: C_frontend-agent (Flutter 앱 `api_client.dart` 생성 기준)
> **기준일**: 2026-05-08
> **버전**: v1
> **Base URL**: `http://<host>:8000/v1`
> **인증**: Bearer JWT (Authorization: Bearer {access_token})

변경 시 D가 PM 경유로 C에 공지한다.

---

## 공통 규칙

- 모든 요청/응답 Content-Type: `application/json`
- 인증이 필요한 엔드포인트: `Authorization: Bearer {access_token}` 헤더 필수
- 오류 응답 형식:
  ```json
  { "detail": "오류 메시지" }
  ```
- 페이지네이션: `limit` (기본 20, 최대 100) + `offset` (기본 0)

---

## 1. 인증 (`/v1/auth`)

### POST /v1/auth/signup — 회원가입

**요청**
```json
{
  "email": "user@example.com",
  "password": "Str0ngP@ss!",
  "nickname": "뮤직팬"
}
```

**응답 201**
```json
{ "message": "회원가입이 완료되었습니다." }
```

**오류**
- `409`: 이메일 중복

---

### POST /v1/auth/login — 로그인

**요청**
```json
{
  "email": "user@example.com",
  "password": "Str0ngP@ss!"
}
```

**응답 200**
```json
{
  "access_token": "eyJhbGci...",
  "refresh_token": "eyJhbGci...",
  "token_type": "bearer"
}
```

**오류**
- `401`: 이메일/비밀번호 불일치
- `429`: 5회 실패로 10분 잠금

---

### POST /v1/auth/logout — 로그아웃

**헤더**: Authorization 필수

**응답 200**
```json
{ "message": "로그아웃되었습니다." }
```

---

### POST /v1/auth/refresh — 토큰 갱신

**요청**
```json
{ "refresh_token": "eyJhbGci..." }
```

**응답 200**
```json
{
  "access_token": "eyJhbGci...",
  "refresh_token": "eyJhbGci...",
  "token_type": "bearer"
}
```

**오류**
- `401`: 유효하지 않거나 만료된 Refresh 토큰

---

## 2. 검색 (`/v1/search`)

### GET /v1/search — 키워드·필터 검색

**헤더**: Authorization 필수

**쿼리 파라미터**

| 파라미터 | 타입 | 필수 | 설명 |
|----------|------|------|------|
| `q` | string | Y | 검색 키워드 (1~200자) |
| `year` | int | N | 발매 연도 (1900~2100) |
| `month` | int | N | 발매 월 (1~12) |
| `genre` | string | N | 장르 (예: 발라드) |
| `mood` | string | N | 감정/분위기 (예: 슬픔) |
| `artist` | string | N | 아티스트 이름 |
| `album` | string | N | 앨범명 |
| `limit` | int | N | 최대 반환 수 (기본 20, 최대 100) |
| `offset` | int | N | 페이지네이션 오프셋 (기본 0) |

**응답 200**
```json
{
  "songs": [
    {
      "song_id": "00000000-0000-0000-0000-000000000010",
      "title": "봄날",
      "year": 2017,
      "month": 2,
      "like_count": 1500000,
      "lyric": "보고 싶다...",
      "released_date": "2017-02-13",
      "artists": [{ "artist_id": "...", "name": "BTS" }],
      "album": { "album_id": "...", "name": "You Never Walk Alone" },
      "genres": [{ "genre_id": "...", "name": "발라드" }],
      "songwriters": [],
      "lyricists": [],
      "mood": "슬픔"
    }
  ],
  "nodes": [
    { "node_id": "http://moodia.kr/song/001", "label": "봄날", "type": "Song", "properties": {} }
  ],
  "edges": [
    { "edge_id": "e-001", "source": "http://moodia.kr/song/001", "target": "http://moodia.kr/artist/001", "type": "PERFORMED_BY" }
  ],
  "total": 1,
  "query_time_ms": 123.4
}
```

---

## 3. 자동완성 (`/v1/autocomplete`)

### GET /v1/autocomplete — 자동완성 (≤300ms 목표)

**헤더**: Authorization 필수

**쿼리 파라미터**

| 파라미터 | 타입 | 필수 | 설명 |
|----------|------|------|------|
| `prefix` | string | Y | 입력 중인 텍스트 (1~50자) |
| `limit` | int | N | 최대 후보 수 (기본 10, 최대 20) |

**응답 200**
```json
{
  "suggestions": ["봄날", "봄봄봄", "봄이 오면"],
  "nodes": [
    { "node_id": "http://moodia.kr/song/001", "label": "봄날", "type": "Song", "properties": {} }
  ]
}
```

---

## 4. 그래프 탐색 (`/v1/explore`)

### GET /v1/explore/{node_id} — N-hop 탐색 (3-hop 3초 목표)

**헤더**: Authorization 필수

**경로 파라미터**

| 파라미터 | 타입 | 설명 |
|----------|------|------|
| `node_id` | string | KG 노드 URI (URL 인코딩 필요) |

**쿼리 파라미터**

| 파라미터 | 타입 | 필수 | 설명 |
|----------|------|------|------|
| `depth` | int | N | 탐색 홉 수 (1~3, 기본 1) |
| `relation` | string | N | 관계 타입 필터 (예: PERFORMED_BY) |

**응답 200**: SearchResult와 동일 구조 (`songs`, `nodes`, `edges`, `total`, `query_time_ms`)

---

## 5. 곡 (`/v1/songs`)

### GET /v1/songs/{song_id} — 곡 상세 조회

**헤더**: Authorization 필수

**응답 200**: Song 객체 (위 검색 결과의 songs 배열 원소와 동일)

**오류**
- `404`: 곡 없음

---

### POST /v1/songs — 곡 등록 (관리자 전용)

**헤더**: Authorization 필수 (role=admin)

**요청**
```json
{
  "title": "봄날",
  "year": 2017,
  "month": 2,
  "artist_ids": ["00000000-0000-0000-0000-000000000001"],
  "album_id": "00000000-0000-0000-0000-000000000002",
  "genre_ids": ["00000000-0000-0000-0000-000000000003"]
}
```

**응답 201**: 생성된 Song 객체

---

## 6. 플레이리스트 (`/v1/playlists`)

### GET /v1/playlists — 내 플레이리스트 목록

**응답 200**: `[Playlist, ...]`

### POST /v1/playlists — 생성

**요청**: `{ "name": "...", "description": "...", "is_public": true }`

**응답 201**: Playlist 객체

### GET /v1/playlists/{playlist_id} — 상세 조회

**응답 200**: Playlist 객체 (songs 포함)

### PUT /v1/playlists/{playlist_id} — 수정

**요청**: `{ "name": "...", "is_public": false }` (부분 업데이트)

**응답 200**: 수정된 Playlist 객체

### DELETE /v1/playlists/{playlist_id} — 삭제

**응답 200**: `{ "message": "..." }`

### POST /v1/playlists/{playlist_id}/songs — 곡 추가

**쿼리**: `song_id=<UUID>`

**응답 201**: `{ "message": "..." }`

### DELETE /v1/playlists/{playlist_id}/songs/{song_id} — 곡 제거

**응답 200**: `{ "message": "..." }`

---

## 7. 즐겨찾기 (`/v1/favorites`)

### GET /v1/favorites — 즐겨찾기 목록

**응답 200**: `[Song, ...]`

### POST /v1/favorites/{song_id} — 즐겨찾기 추가

**응답 201**: `{ "message": "..." }`

**오류**
- `409`: 이미 추가된 곡

### DELETE /v1/favorites/{song_id} — 즐겨찾기 제거

**응답 200**: `{ "message": "..." }`

**오류**
- `404`: 즐겨찾기에 없는 곡

---

## 8. 운영

### GET /healthz — 헬스체크

인증 불필요.

**응답 200**
```json
{ "status": "ok", "version": "1.0.0" }
```

---

## Song 객체 전체 스키마

```json
{
  "song_id": "UUID",
  "title": "string",
  "year": "int | null",
  "month": "int | null",
  "like_count": "int",
  "lyric": "string | null",
  "released_date": "date (YYYY-MM-DD) | null",
  "artists": [{ "artist_id": "UUID", "name": "string" }],
  "album": { "album_id": "UUID", "name": "string" } ,
  "genres": [{ "genre_id": "UUID", "name": "string" }],
  "songwriters": [{ "songwriter_id": "UUID", "name": "string" }],
  "lyricists": [{ "lyricist_id": "UUID", "name": "string" }],
  "mood": "string | null"
}
```

## GraphNode 스키마

```json
{
  "node_id": "string (KG URI)",
  "label": "string",
  "type": "Song | Artist | Album | Genre | Mood | ...",
  "properties": {}
}
```

## GraphEdge 스키마

```json
{
  "edge_id": "string",
  "source": "string (node_id)",
  "target": "string (node_id)",
  "type": "PERFORMED_BY | IN_ALBUM | HAS_GENRE | HAS_MOOD | SIMILAR_TO | INFLUENCED_BY | FEATURED_IN | COMPOSED_BY"
}
```
