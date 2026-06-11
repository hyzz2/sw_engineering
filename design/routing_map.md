# 라우팅 맵 — Moodia 화면 이동 흐름

> 구현: `moodia_app/lib/routes/app_router.dart` (GoRouter)
> 경로 상수: `moodia_app/lib/routes/route_paths.dart`

---

## 화면 목록

| 화면 | 경로 | 파일 |
|---|---|---|
| SplashScreen | `/` | `screens/splash_screen.dart` |
| LoginScreen | `/login` | `screens/login_screen.dart` |
| HomeScreen | `/home` | `screens/home_screen.dart` |
| SearchScreen | `/search` | `screens/search_screen.dart` |
| SongDetailScreen | `/song/:songId` | `screens/song_detail_screen.dart` |
| PlaylistScreen | `/playlist` | `screens/playlist_screen.dart` |
| MypageScreen | `/mypage` | `screens/mypage_screen.dart` |

---

## 이동 흐름도

```
앱 시작
   │
   ▼
[SplashScreen /]  ── 2초 대기 ──►  [LoginScreen /login]
                                         │
                          로그인 성공     │
                                         ▼
                                  [HomeScreen /home]
                                    │    │    │
                          검색 탭   │    │    │  마이페이지 탭
                                    │    │    │
                    ┌───────────────┘    │    └──────────────────┐
                    ▼                    │                        ▼
            [SearchScreen /search]       │              [MypageScreen /mypage]
                    │                   │
             곡 선택│                   │ 플레이리스트 탭
                    ▼                   ▼
         [SongDetailScreen          [PlaylistScreen
          /song/:songId]             /playlist]
                    │
            관련 곡 탭               플레이리스트 추가
                    │                   ▲
                    └───────────────────┘

로그아웃:
[MypageScreen] ──► [LoginScreen /login]
```

---

## 라우팅 규칙

1. **초기 진입**: `/` (SplashScreen) → 2초 후 자동으로 `/login`
2. **인증 리다이렉트** (추후 구현):
   - 유효 JWT 존재 → `/login` 접근 시 `/home`으로 리다이렉트
   - JWT 없음/만료 → 보호된 화면 접근 시 `/login`으로 리다이렉트
3. **딥링크**: `/song/:songId` 로 외부에서 직접 진입 가능
4. **BottomNavigationBar**: Home(0) / Search(1) / Playlist(2) / Mypage(3)
5. **404**: GoRouter errorBuilder → `_NotFoundScreen`

---

## GoRouter 설정 요약

```dart
GoRouter(
  initialLocation: '/',        // SplashScreen
  routes: [
    GoRoute(path: '/'),         // SplashScreen
    GoRoute(path: '/login'),    // LoginScreen
    GoRoute(path: '/home'),     // HomeScreen
    GoRoute(path: '/search'),   // SearchScreen
    GoRoute(path: '/song/:songId'), // SongDetailScreen
    GoRoute(path: '/playlist'), // PlaylistScreen
    GoRoute(path: '/mypage'),   // MypageScreen
  ],
)
```

---

## D 백엔드 의존 화면

| 화면 | D API 엔드포인트 |
|---|---|
| LoginScreen | `POST /auth/login` |
| HomeScreen | `GET /recommendations` (추후) |
| SearchScreen | `GET /autocomplete?q=`, `GET /search` |
| SongDetailScreen | `GET /songs/{id}`, `GET /songs/{id}/graph` |
| PlaylistScreen | `GET /playlists`, `POST /playlists`, `PATCH /playlists/{id}`, `DELETE /playlists/{id}` |
| MypageScreen | `GET /users/me` |
