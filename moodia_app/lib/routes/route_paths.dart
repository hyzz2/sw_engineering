/// Moodia 라우트 경로 상수
///
/// GoRouter의 path 파라미터와 1:1 대응.
/// 경로 변경 시 이 파일만 수정하면 전체 반영.
abstract final class RoutePaths {
  /// 스플래시 (앱 진입점)
  static const String splash = '/';

  /// 로그인
  static const String login = '/login';

  /// 회원가입
  static const String signup = '/signup';

  /// 홈
  static const String home = '/home';

  /// 검색 (자동완성 + 결과)
  static const String search = '/search';

  /// 곡 상세 — :songId 파라미터
  static const String songDetail = '/song/:songId';

  /// 곡 상세 경로 생성 헬퍼
  static String songDetailOf(String songId) => '/song/$songId';

  /// 플레이리스트 목록
  static const String playlist = '/playlist';

  /// 마이페이지
  static const String mypage = '/mypage';

  /// 즐겨찾기
  static const String favorites = '/favorites';

  /// 사용자 공개 프로필 — :userId
  static const String userProfile = '/user/:userId';
  static String userProfileOf(int uid) => '/user/$uid';

  /// 앨범 — :albumId (예: album_10346650)
  static const String album = '/album/:albumId';
  static String albumOf(String aid) => '/album/$aid';

  /// 아티스트 — :artistId (예: artist_방탄소년단)
  static const String artist = '/artist/:artistId';
  static String artistOf(String aid) => '/artist/$aid';
}
