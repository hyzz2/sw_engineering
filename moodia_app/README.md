# Moodia App

> 지식그래프(RDF/OWL + SPARQL + LLM) 기반 노래 검색·감정 분석 Flutter 앱

## 요구 사항

| 도구 | 버전 |
|---|---|
| Flutter | 3.22 이상 |
| Dart SDK | 3.0 이상 |
| Android Studio / Xcode | 최신 안정 버전 |

## 빌드 및 실행

```bash
# 1. 의존성 설치
flutter pub get

# 2. 코드 생성 (Riverpod generator)
dart run build_runner build --delete-conflicting-outputs

# 3. 개발 서버 실행
flutter run

# 4. 특정 디바이스 지정 실행
flutter run -d <device-id>

# 디바이스 목록 확인
flutter devices
```

## 프로젝트 구조

```
lib/
├── main.dart               # 앱 엔트리포인트
├── theme/
│   ├── app_theme.dart      # ThemeMode 상태 Provider
│   ├── app_colors.dart     # 컬러 토큰
│   ├── app_typography.dart # 타이포그래피 토큰
│   ├── light_theme.dart    # 라이트 ThemeData
│   └── dark_theme.dart     # 다크 ThemeData
├── routes/
│   ├── app_router.dart     # GoRouter 설정
│   └── route_paths.dart    # 경로 상수
├── screens/
│   ├── splash_screen.dart
│   ├── login_screen.dart
│   ├── home_screen.dart
│   ├── search_screen.dart
│   ├── song_detail_screen.dart
│   ├── playlist_screen.dart
│   └── mypage_screen.dart
├── services/
│   ├── api_client.dart     # Dio HTTP 클라이언트
│   └── auth_service.dart   # JWT 저장/갱신
└── models/
    └── song.dart           # Song 데이터 모델
```

## 주요 의존성

| 패키지 | 용도 |
|---|---|
| flutter_riverpod | 상태 관리 |
| go_router | 선언형 라우팅 |
| dio | HTTP 클라이언트 |
| flutter_secure_storage | JWT 안전 저장 |
| graphview | 그래프 시각화 (design/graph_lib_choice.md 참조) |
| intl | 날짜/숫자 국제화 |
| shared_preferences | 경량 로컬 저장 |

## 환경 변수

`.env` 파일을 프로젝트 루트에 생성하고 아래 변수를 설정:

```
# D 백엔드 API 주소 (개발)
API_BASE_URL=http://localhost:8000
```

> `.env` 파일은 `.gitignore`에 포함되어 있습니다. 절대 커밋하지 마세요.

## 디자인 결정사항

자세한 내용은 `../design/` 디렉토리 참조:
- `state_management.md` — Riverpod 선택 근거
- `graph_lib_choice.md` — 그래프 라이브러리 선정
- `tokens_light.md`, `tokens_dark.md` — 디자인 토큰
- `routing_map.md` — 화면 이동 흐름도
