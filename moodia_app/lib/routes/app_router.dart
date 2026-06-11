import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../screens/splash_screen.dart';
import '../screens/login_screen.dart';
import '../screens/signup_screen.dart';
import '../screens/home_screen.dart';
import '../screens/search_screen.dart';
import '../screens/song_detail_screen.dart';
import '../screens/playlist_screen.dart';
import '../screens/mypage_screen.dart';
import '../screens/favorites_screen.dart';
import '../screens/user_profile_screen.dart';
import '../screens/album_screen.dart';
import '../screens/artist_screen.dart';
import '../api/api_client.dart';
import 'route_paths.dart';

/// GoRouter 인스턴스 Provider
///
/// main.dart의 MaterialApp.router(routerConfig: ...) 에 전달.
/// 인증 상태에 따른 redirect 로직은 추후 auth_service와 연동하여 추가.
// 로그인 필요한 경로
const _protected = {
  RoutePaths.mypage,
  RoutePaths.favorites,
  RoutePaths.playlist,
};

final appRouterProvider = Provider<GoRouter>((ref) {
  return GoRouter(
    initialLocation: RoutePaths.splash,
    debugLogDiagnostics: false,
    redirect: (context, state) {
      final loc = state.matchedLocation;
      if (_protected.contains(loc) && !ApiClient.isLoggedIn) {
        return RoutePaths.login;
      }
      return null;
    },
    routes: [
      // ── 스플래시 ──────────────────────────────────────────────────
      GoRoute(
        path: RoutePaths.splash,
        builder: (context, state) => const SplashScreen(),
      ),

      // ── 로그인 ────────────────────────────────────────────────────
      GoRoute(
        path: RoutePaths.login,
        builder: (context, state) => const LoginScreen(),
      ),

      // ── 회원가입 ──────────────────────────────────────────────────
      GoRoute(
        path: RoutePaths.signup,
        builder: (context, state) => const SignupScreen(),
      ),

      // ── 홈 ───────────────────────────────────────────────────────
      GoRoute(
        path: RoutePaths.home,
        builder: (context, state) => const HomeScreen(),
      ),

      // ── 검색 ─────────────────────────────────────────────────────
      GoRoute(
        path: RoutePaths.search,
        builder: (context, state) => const SearchScreen(),
      ),

      // ── 곡 상세 (:songId) ─────────────────────────────────────────
      GoRoute(
        path: RoutePaths.songDetail,
        builder: (context, state) {
          final songId = state.pathParameters['songId'] ?? '';
          return SongDetailScreen(songId: songId);
        },
      ),

      // ── 플레이리스트 ──────────────────────────────────────────────
      GoRoute(
        path: RoutePaths.playlist,
        builder: (context, state) => const PlaylistScreen(),
      ),

      // ── 마이페이지 ────────────────────────────────────────────────
      GoRoute(
        path: RoutePaths.mypage,
        builder: (context, state) => const MypageScreen(),
      ),

      // ── 즐겨찾기 ──────────────────────────────────────────────────
      GoRoute(
        path: RoutePaths.favorites,
        builder: (context, state) => const FavoritesScreen(),
      ),

      // ── 사용자 공개 프로필 (:userId) ──────────────────────────────
      GoRoute(
        path: RoutePaths.userProfile,
        builder: (context, state) {
          final uid = int.tryParse(state.pathParameters['userId'] ?? '0') ?? 0;
          return UserProfileScreen(userId: uid);
        },
      ),

      // ── 앨범 (:albumId) ──────────────────────────────────────────
      GoRoute(
        path: RoutePaths.album,
        builder: (context, state) =>
            AlbumScreen(albumId: state.pathParameters['albumId'] ?? ''),
      ),

      // ── 아티스트 (:artistId) ─────────────────────────────────────
      GoRoute(
        path: RoutePaths.artist,
        builder: (context, state) =>
            ArtistScreen(artistId: state.pathParameters['artistId'] ?? ''),
      ),
    ],

    // 404 처리
    errorBuilder: (context, state) => _NotFoundScreen(error: state.error),
  );
});

/// 라우트 미등록 경로 접근 시 표시되는 임시 화면
class _NotFoundScreen extends StatelessWidget {
  const _NotFoundScreen({this.error});
  final Exception? error;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('페이지를 찾을 수 없습니다')),
      body: Center(
        child: Text(error?.toString() ?? '알 수 없는 오류'),
      ),
    );
  }
}
