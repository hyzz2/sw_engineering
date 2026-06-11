# [완료 보고] Flutter 앱 스켈레톤 구축 (3차 스프린트 P1)

- 에이전트: C_frontend
- 일자: 2026-05-08
- 관련 백로그/스프린트: P1, Sprint #3

---

## 무엇을 했는가

- `moodia_app/pubspec.yaml` 작성 — flutter_riverpod, go_router, dio, flutter_secure_storage, graphview, intl, shared_preferences 의존성 정의
- `lib/main.dart` — ProviderScope + MaterialApp.router + 라이트/다크 테마 연결
- `lib/theme/` — app_colors.dart(컬러 토큰), app_typography.dart(타이포 토큰), light_theme.dart, dark_theme.dart, app_theme.dart(ThemeMode Provider)
- `lib/routes/` — route_paths.dart(경로 상수), app_router.dart(GoRouter 7개 라우트)
- `lib/screens/` — splash(2초 자동 라우팅), login, home, search, song_detail, playlist, mypage 7개 placeholder 화면
- `lib/services/` — api_client.dart(Dio + AuthInterceptor), auth_service.dart(JWT 저장/갱신)
- `lib/models/song.dart` — Song 데이터 모델 (fromJson/toJson)
- `.gitignore`, `README.md` 작성
- `design/` — state_management.md, graph_lib_choice.md, tokens_light.md, tokens_dark.md, routing_map.md 5개 결정 문서

---

## 왜 했는가 (목적/근거)

3차 스프린트 P1 목표: D 백엔드 연동 전에 Flutter 프로젝트 구조를 확립해 팀 C 개발 속도를 높이고, 라우팅/테마/디자인 토큰을 명확히 정의함으로써 이후 화면 구현(P2)이 일관성 있게 진행되도록 한다.

---

## 결과/산출물 경로

```
C_frontend-agent/
├── moodia_app/
│   ├── pubspec.yaml
│   ├── .gitignore
│   ├── README.md
│   └── lib/
│       ├── main.dart
│       ├── theme/
│       │   ├── app_theme.dart
│       │   ├── app_colors.dart
│       │   ├── app_typography.dart
│       │   ├── light_theme.dart
│       │   └── dark_theme.dart
│       ├── routes/
│       │   ├── app_router.dart
│       │   └── route_paths.dart
│       ├── screens/
│       │   ├── splash_screen.dart
│       │   ├── login_screen.dart
│       │   ├── home_screen.dart
│       │   ├── search_screen.dart
│       │   ├── song_detail_screen.dart
│       │   ├── playlist_screen.dart
│       │   └── mypage_screen.dart
│       ├── services/
│       │   ├── api_client.dart
│       │   └── auth_service.dart
│       └── models/
│           └── song.dart
└── design/
    ├── state_management.md
    ├── graph_lib_choice.md
    ├── tokens_light.md
    ├── tokens_dark.md
    └── routing_map.md
```

---

## 핵심 결정사항

| 항목 | 결정 | 근거 |
|---|---|---|
| 상태 관리 | flutter_riverpod 2.x | BloC 대비 보일러플레이트 최소, 소규모 팀에 적합 |
| 라우팅 | go_router 13.x | 선언형, 딥링크, 파라미터 처리 간단 |
| 그래프 라이브러리 | graphview (1차 채택) | 다양한 레이아웃 알고리즘, Widget 커스텀, 문서 풍부 |
| JWT 저장 | flutter_secure_storage | iOS Keychain / Android EncryptedSharedPreferences 자동 사용 |
| 테마 | Material 3 + 커스텀 ColorScheme | 핑크/오렌지 그라데이션 브랜드 색상 완전 반영 |

---

## 다음 작업 / 의존 관계

- **D 백엔드 인계 사항**: `D_backend-agent/api/openapi.yaml` 확정 후 `services/api_client.dart` 실제 엔드포인트 구현 요청 (PM 경유)
- **P2 예정 (C_frontend)**:
  - 검색 자동완성 debounce 구현 (≤300ms)
  - graphview POC — song_detail 화면 그래프 렌더링
  - 플레이리스트 CRUD UI 완성
  - D API 연동 후 실제 데이터 표시
- **PM 확인 사항**: TODO_LIST.md P1 항목 완료 처리 요청
