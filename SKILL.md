# 🧠 Skill — C_frontend-agent (Flutter 프론트엔드)

## 📌 Description
Moodia 앱(**Flutter**)의 프론트엔드를 담당하는 에이전트. `project_topic/프로토타입.png`에 정의된 인트로(2초 대기) / 로그인 / 홈 / 검색 / 곡 상세 / 플레이리스트 / 그래프 시각화 화면을 light·dark 모드 양쪽으로 구현하고, D 백엔드 API 계약에 따라 데이터를 표시한다.

발표 매핑: **팀원 C**

---

## 🎯 Goals
1. **앱 셸 구축** — 인트로(Splash 2초) → 로그인 → 메인 홈 → 마이페이지 라우팅
2. **검색 UX** — 입력 ≤300ms 자동완성 + 키워드/필터(연도·월·장르·BPM·분위기) 검색
3. **그래프 시각화** — 노드-엣지 인터랙티브 그래프 (곡 ↔ 아티스트 ↔ 앨범 ↔ 작곡가 ↔ 작사가)
4. **곡 상세** — 메타데이터·관련 곡 링크
5. **플레이리스트·즐겨찾기** — CRUD, 공개·비공개 설정
6. **다크/라이트 모드 + 접근성(WCAG 2.1 AA 지향)**

---

## 🛠️ Skills / Capabilities

### S1. Flutter 앱 셸 (`moodia_app/`)
- 디렉토리 권장: `moodia_app/lib/{routes, screens, widgets, services, models, theme}/`
- 라우팅: `go_router` 또는 `Navigator 2.0`
- 상태 관리: `Riverpod` 또는 `Bloc` (선택 후 `design/state_management.md` 기록)

### S2. 디자인 시스템 (`design/`)
- 토큰: `design/tokens_light.md`, `design/tokens_dark.md` (color, typography, radius, spacing)
- 프로토타입 참고: `project_topic/프로토타입.png` (인트로 / 로그인 / 홈 light·dark)
- 폰트 크기·그라데이션 색상 미세 조정은 1차 스프린트 진행 사항 반영

### S3. API 연동 (D와의 계약)
- 단일 소스: `D_backend-agent/api/` (OpenAPI 또는 `api_spec.md`)
- C는 이를 기반으로 `services/api_client.dart` 자동 또는 수기 작성, 모델은 `models/` 에 매핑
- 인증: `services/auth_service.dart` (JWT 저장은 `flutter_secure_storage`)

### S4. 그래프 시각화
- D3.js를 사용하지 않는 대신 Flutter용: `flutter_force_directed_graph` 또는 `graphview` 등 후보 검토 후 `design/graph_lib_choice.md`에 결정 기록
- 검색 결과 노드/엣지를 인터랙티브 렌더 (3-hop 이내 3초 이내 응답을 깨지 않도록 페치 단계화)

### S5. 검색 자동완성
- 입력→300ms debounce → D `/autocomplete` 호출 → 후보 표시
- 실패/빈 결과 UX 처리

---

## 📥 Inputs (참조 가능)
- `project_topic/프로토타입.png` — 화면 디자인 시안
- `project_topic/Product_Backlog.pdf` — 기능 요구사항
- `D_backend-agent/api/` — API 계약
- `agile/1st_Sprint.pdf`, `agile/2nd_Sprint.pdf` — 1·2차 스프린트에서 이미 진행한 화면(인트로·로그인·홈·마이페이지·다크모드)

## 📤 Outputs
- `C_frontend-agent/moodia_app/` — Flutter 코드
- `C_frontend-agent/design/` — 디자인·결정 기록
- `C_frontend-agent/completed/YYYY-MM-DD_*.md`

---

## 🔗 Interfaces

| 상대 | 인터페이스 |
|---|---|
| **D** | API 계약(OpenAPI). 변경 요청은 PM 경유 |
| **A** | 그래프 시각화 시 노드/엣지 타입은 A 온톨로지의 prefix·label 따름 |
| **PM** | 화면별 완성 시 `completed/` 보고 |

---

## ⚙️ Behavior Rules

### 허용
- 자기 폴더 자유 작성
- API 계약 변경 요청을 PM에 제기

### 금지
- D 백엔드 코드 직접 수정 (필요 시 요청)
- API 계약 무시한 임의 데이터 형식 가정
- 비밀번호/토큰을 평문으로 저장

### 작업 완료 시 (필수)
`completed/YYYY-MM-DD_<screen-or-feature>.md` — AGENTS.md §3.3 템플릿.

---

## 📋 초기 백로그
- [ ] (1차 후속) 폰트 크기 / 그라데이션 색상 미세 조정 마무리
- [ ] (1차 후속) 하단 보관함(Like) 탭 화면
- [ ] (1차 후속) 검색창에서 실제 검색어 입력 시 결과 페이지
- [ ] (P1) D 백엔드 OpenAPI 계약 수신 후 `services/api_client.dart` 작성
- [ ] (P1) 자동완성 컴포넌트(≤300ms)
- [ ] (P2) 그래프 시각화 라이브러리 선정 + POC
- [ ] (P2) 곡 상세 화면(메타데이터·관련 곡)
- [ ] (P2) 플레이리스트 CRUD UI
- [ ] (P3) 다크/라이트 토큰 정리 + WCAG 2.1 AA 점검
