import 'package:dio/dio.dart';

/// Moodia API Dio 클라이언트 (Placeholder)
///
/// baseUrl: D 백엔드 FastAPI 서버 주소 (환경변수 또는 const 설정)
/// 실제 운영 시 .env 또는 --dart-define 으로 주입 권장.
///
/// TODO (D 백엔드 OpenAPI 계약 확정 후):
///   - Interceptor: Authorization 헤더 자동 주입 (Bearer JWT)
///   - Interceptor: 401 발생 시 refresh token으로 자동 재발급
///   - BaseOptions timeout 설정
///   - 에러 응답 공통 처리

const String _kBaseUrl = 'http://localhost:8000'; // 개발용 기본값

class ApiClient {
  ApiClient._();

  static final ApiClient instance = ApiClient._();

  late final Dio _dio = Dio(
    BaseOptions(
      baseUrl: _kBaseUrl,
      connectTimeout: const Duration(seconds: 10),
      receiveTimeout: const Duration(seconds: 15),
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
      },
    ),
  )..interceptors.addAll([
      _AuthInterceptor(),
      LogInterceptor(
        requestBody: false,
        responseBody: false,
      ),
    ]);

  Dio get dio => _dio;
}

/// JWT 자동 주입 인터셉터 (Placeholder)
///
/// TODO: flutter_secure_storage에서 accessToken 읽어 헤더에 삽입.
///       401 수신 시 refreshToken으로 재발급 → 원래 요청 재시도.
class _AuthInterceptor extends Interceptor {
  @override
  void onRequest(
    RequestOptions options,
    RequestInterceptorHandler handler,
  ) {
    // TODO: final token = await AuthService.instance.getAccessToken();
    //       options.headers['Authorization'] = 'Bearer $token';
    handler.next(options);
  }

  @override
  void onError(DioException err, ErrorInterceptorHandler handler) {
    if (err.response?.statusCode == 401) {
      // TODO: 토큰 갱신 로직
    }
    handler.next(err);
  }
}
