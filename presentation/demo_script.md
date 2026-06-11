# Moodia 최종 발표 데모 시나리오

> **작성**: pm-agent / 2026-05-08
> **상태**: 초안 (실제 구현 완료 후 스크린샷 첨부)
> **대상**: 최종 발표 (6차 스프린트 종료, ~2026-06-30 예정)

---

## 메인 시나리오: "90년대 록 장르의 슬픈 곡 추천해줘"

> 사용자: 대학생 민준 (음악을 통해 감성을 탐구하고 싶음)

---

### Step 0. 앱 시작 — Splash 화면

- 발표자: **C (Flutter)**
- Moodia 로고 2초 표시 후 자동으로 로그인 화면 전환
- 기여: **[C: `splash_screen.dart`, 2초 타이머 + GoRouter 자동 이동]**

```
[화면 캡처 placeholder: Splash 화면 — Moodia 로고, 핑크/오렌지 그라데이션]
```

---

### Step 1. 로그인

- 발표자: **D (FastAPI) + C (Flutter)**
- 민준이 이메일·비밀번호 입력 → 로그인 버튼 탭
- 내부 동작:
  - **[C: `login_screen.dart` → `auth_service.dart`]** — Dio로 POST 요청
  - **[D: `POST /v1/auth/login`]** — bcrypt 검증, JWT Access(15분)/Refresh(7일) 발급
  - **[C: `flutter_secure_storage`]** — JWT를 기기 보안 저장소에 저장
- 로그인 성공 → 홈 화면 이동

```
[화면 캡처 placeholder: 로그인 화면 → 홈 화면 전환]
```

---

### Step 2. 홈 화면 탐색

- 발표자: **C (Flutter)**
- 가로 스크롤 카드 리스트 (추천 곡, 인기 장르)
- 기여: **[C: `home_screen.dart`, 가로 스크롤 + 더미→실데이터 전환]**

```
[화면 캡처 placeholder: 홈 화면 — 가로 스크롤 카드]
```

---

### Step 3. 검색창 진입 + 자동완성

- 발표자: **C (Flutter) + D (FastAPI)**
- 민준이 검색창 탭 → 검색 화면 이동
- "90년대 록" 입력 시작:
  - 300ms debounce 후 자동완성 API 호출
  - **[C: `search_screen.dart`, debounce Timer]**
  - **[D: `GET /v1/autocomplete?q=90년대+록`]** — Redis 캐시 우선 조회 (TTL 5분)
  - **[A: SPARQL Q4 prefix 매칭 쿼리]** — `?title WHERE { ?s ms:title ?title. FILTER(STRSTART(?title, "90년대 록")) }`
  - 드롭다운으로 후보 5개 표시: "90년대 록", "록 발라드", "록 그런지" 등
- 기여: **[C: 자동완성 UI] [D: `/autocomplete`] [A: SPARQL prefix 매칭]**

```
[화면 캡처 placeholder: 검색창 자동완성 드롭다운]
```

---

### Step 4. 검색 실행 — 감정 필터 포함

- 발표자: **D (FastAPI) + A (KG) + B (ML)**
- "90년대 록 슬픔" 검색 실행:
  - **[C: `search_screen.dart`]** — Bearer 토큰 포함 GET 요청
  - **[D: `GET /v1/search?q=90년대+록+슬픔&genre=록&era=90s&mood=슬픔`]**
    - SPARQL 클라이언트로 A의 Fuseki 호출
  - **[A: SPARQL Q3 — 장르+연대+Mood 복합 필터]**
    ```sparql
    SELECT ?song ?title ?artist WHERE {
      ?song ms:hasGenre msd:Rock ;
            ms:hasMood  msd:Sadness ;
            ms:year     ?year ;
            ms:title    ?title ;
            ms:performedBy/ms:name ?artist .
      FILTER(?year >= 1990 && ?year < 2000)
    }
    ```
  - **[B: `HAS_MOOD` 태그]** — 베이스라인 모델이 가사 → 슬픔 자동 분류 후 KG에 적재된 결과 활용
  - **[D: JSON 변환 + Redis 캐시 저장]** — 결과 1.5초 내 반환
- 검색 결과 리스트 표시 (곡명, 아티스트, 장르, Mood 뱃지)

```
[화면 캡처 placeholder: 검색 결과 리스트 — 90년대 록 슬픔 곡 5건]
```

---

### Step 5. 곡 상세 화면 + 그래프 탐색

- 발표자: **C (Flutter) + A (KG) + D (FastAPI)**
- 결과 중 "마지막 잎새 - 부활" 탭 → 곡 상세 화면
- **[D: `GET /v1/songs/{song_id}`]** — 곡 메타데이터 + 관련 노드 조회
- **[A: SPARQL Q6 N-hop 그래프 탐색]** — 연결 아티스트·장르·앨범·유사 곡 조회
- **[C: graphview 위젯]** — 노드(곡·아티스트·앨범·장르)와 엣지(관계)를 인터랙티브 그래프로 렌더링
  - 노드 탭 → 해당 엔티티 상세로 이동 가능
- 기여: **[C: 그래프 시각화 UI] [D: `/songs/{id}` + `/explore/{node_id}`] [A: N-hop SPARQL]**

```
[화면 캡처 placeholder: 곡 상세 화면 + graphview 노드-엣지 시각화]
```

---

### Step 6. 즐겨찾기 추가

- 발표자: **C (Flutter) + D (FastAPI)**
- 하트 아이콘 탭
- **[C: 즐겨찾기 버튼 → `POST /v1/favorites/{song_id}`]**
- **[D: `POST /v1/favorites/{song_id}`]** — PostgreSQL 즐겨찾기 테이블 저장
- 하트 아이콘 색 변경 (즉시 피드백)

```
[화면 캡처 placeholder: 즐겨찾기 추가 전/후 하트 아이콘]
```

---

### Step 7. 플레이리스트 추가

- 발표자: **C (Flutter) + D (FastAPI)**
- 플레이리스트 추가 버튼 탭 → 기존 플레이리스트 선택 or 새 플레이리스트 생성
- **[C: 플레이리스트 선택 모달]**
- **[D: `POST /v1/playlists/{id}/songs`]** — 곡 추가 저장
- 완료 토스트 메시지

```
[화면 캡처 placeholder: 플레이리스트 추가 모달 + 완료 토스트]
```

---

### Step 8. B 에이전트 하이라이트 — 자동 태깅 시연

- 발표자: **B (ML)**
- 별도 Jupyter Notebook 또는 터미널 시연:
  - 가사 한 문장 입력 → KoBERT 감정 분류 → "슬픔" 출력
  - 출력 트리플 예시: `msd:Song_001 ms:hasMood msd:Sadness .`
  - KG에 자동 적재되어 Step 4 검색 결과에 반영됨을 설명
- 기여: **[B: 감정 분류 모델 + 자동 태깅 파이프라인]**

```
[화면 캡처 placeholder: 자동 태깅 결과 터미널 출력]
```

---

## 백업 시나리오 (실패 대비)

> 네트워크 오류·Fuseki 다운 등 Live 데모 실패 시 전환

### 백업 A: 미리 녹화된 영상 재생

- Step 3~7을 미리 녹화한 화면 영상(MP4) 재생
- 발표자가 내레이션으로 각 단계 설명
- 준비물: `pm-agent/presentation/assets/demo_backup.mp4` (구현 완료 후 촬영)

### 백업 B: SPARQL Workbench 직접 시연

- Fuseki 작동 시: SPARQL Workbench에서 Q3 쿼리 직접 실행 후 JSON 결과 표시
- Flutter 앱 대신 결과 데이터를 화면에 붙여넣기로 시각화

### 백업 C: 슬라이드 + 스크린샷

- 개발 완료 시점에 촬영해둔 각 Step 스크린샷 슬라이드로 대체

---

## 발표 시간 배분 (안)

| 섹션 | 시간 | 발표자 |
|---|---|---|
| 프로젝트 소개 (배경·목표) | 3분 | PM (전수현) |
| KG 아키텍처 (온톨로지·Fuseki) | 4분 | A (최현정) |
| ML 모델 (감정 분류·자동 태깅) | 4분 | B (전수현) |
| 백엔드 API (FastAPI·인증·검색) | 4분 | D (최미령) |
| 라이브 데모 (Step 0~8) | 8분 | C (이정우) 주도, 전체 협조 |
| Q&A | 5분 | 전체 |
| **합계** | **28분** | |

---

## 체크리스트 (발표 전 점검)

- [ ] Fuseki 인스턴스 구동 확인 (`/moodia/ping` 200 OK)
- [ ] FastAPI 서버 구동 확인 (`/healthz` 200 OK)
- [ ] Flutter 앱 빌드 + 실기기 또는 에뮬레이터 연결
- [ ] JWT 만료 시간 확인 (데모 중 Access 토큰 만료 방지)
- [ ] 백업 영상 MP4 준비
- [ ] 발표 슬라이드 최종본 확인
