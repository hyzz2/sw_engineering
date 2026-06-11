import 'package:flutter_secure_storage/flutter_secure_storage.dart';

/// JWT 인증 서비스 (Placeholder)
///
/// flutter_secure_storage를 사용해 accessToken / refreshToken을 안전하게 저장.
///
/// TODO (D 백엔드 /auth/* 엔드포인트 확정 후):
///   - login(email, password) → POST /auth/login
///   - logout() → 로컬 토큰 삭제 + (선택) POST /auth/logout
///   - refreshToken() → POST /auth/refresh
///   - isLoggedIn() → accessToken 유효성 검사
class AuthService {
  AuthService._();

  static final AuthService instance = AuthService._();

  static const _storage = FlutterSecureStorage(
    aOptions: AndroidOptions(encryptedSharedPreferences: true),
    iOptions: IOSOptions(
      accessibility: KeychainAccessibility.first_unlock_this_device,
    ),
  );

  static const _keyAccessToken = 'access_token';
  static const _keyRefreshToken = 'refresh_token';

  // ── Token CRUD ──────────────────────────────────────────────────

  Future<void> saveTokens({
    required String accessToken,
    required String refreshToken,
  }) async {
    await Future.wait([
      _storage.write(key: _keyAccessToken, value: accessToken),
      _storage.write(key: _keyRefreshToken, value: refreshToken),
    ]);
  }

  Future<String?> getAccessToken() =>
      _storage.read(key: _keyAccessToken);

  Future<String?> getRefreshToken() =>
      _storage.read(key: _keyRefreshToken);

  Future<void> clearTokens() async {
    await Future.wait([
      _storage.delete(key: _keyAccessToken),
      _storage.delete(key: _keyRefreshToken),
    ]);
  }

  // ── Auth state ──────────────────────────────────────────────────

  /// accessToken 존재 여부 (만료 여부는 서버 검증 필요)
  Future<bool> isLoggedIn() async {
    final token = await getAccessToken();
    return token != null && token.isNotEmpty;
  }

  // ── API calls (placeholder) ─────────────────────────────────────

  /// 로그인
  /// TODO: ApiClient.instance.dio.post('/auth/login', data: {...}) 구현
  Future<void> login({
    required String email,
    required String password,
  }) async {
    // placeholder: 실제 구현 시 DioException 처리 포함
    throw UnimplementedError('D 백엔드 /auth/login 엔드포인트 연동 필요');
  }

  /// 로그아웃
  Future<void> logout() async {
    await clearTokens();
    // TODO: POST /auth/logout (서버 측 토큰 무효화)
  }

  /// 토큰 갱신
  /// TODO: POST /auth/refresh 구현 후 새 accessToken 저장
  Future<void> refreshToken() async {
    throw UnimplementedError('D 백엔드 /auth/refresh 엔드포인트 연동 필요');
  }
}
