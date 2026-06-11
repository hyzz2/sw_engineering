// lib/api/api_client.dart — D 백엔드 OpenAPI 계약 기반 자동 생성 (2026-05-09)
//
// 사용:
//   final client = ApiClient(baseUrl: 'http://localhost:8000/v1');
//   await client.login(email, password);
//   final result = await client.search(q: '슬픈 발라드', mood: '슬픔');
//
// 인증: client.login() 호출 시 access/refresh 토큰을 flutter_secure_storage에 저장.
//       이후 모든 요청에 Authorization: Bearer {access_token} 자동 부착.

import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

import 'models.dart';

class ApiClient {
  final Dio _dio;
  final FlutterSecureStorage _storage;
  static const _kAccess = 'moodia_access_token';
  static const _kRefresh = 'moodia_refresh_token';
  // in-memory fallback (secureStorage가 Web에서 실패할 때를 위함)
  static String? _memAccess;
  static String? _memRefresh;

  /// 인메모리 토큰 보유 여부 (로그인 가드용).
  static bool get isLoggedIn => _memAccess != null && _memAccess!.isNotEmpty;

  ApiClient({required String baseUrl, FlutterSecureStorage? storage})
      : _dio = Dio(BaseOptions(
          baseUrl: baseUrl,
          connectTimeout: const Duration(seconds: 5),
          receiveTimeout: const Duration(seconds: 10),
          headers: {'Content-Type': 'application/json'},
        )),
        _storage = storage ?? const FlutterSecureStorage() {
    _dio.interceptors.add(InterceptorsWrapper(
      onRequest: (options, handler) async {
        String? token = _memAccess;
        if (token == null) {
          try { token = await _storage.read(key: _kAccess); } catch (_) {}
        }
        if (token != null && token.isNotEmpty) {
          options.headers['Authorization'] = 'Bearer $token';
        }
        handler.next(options);
      },
      onError: (e, handler) async {
        // 401 → refresh 시도
        if (e.response?.statusCode == 401) {
          final refreshed = await _refreshToken();
          if (refreshed) {
            // 원래 요청 재시도
            final original = e.requestOptions;
            final newToken = await _storage.read(key: _kAccess);
            original.headers['Authorization'] = 'Bearer $newToken';
            try {
              final response = await _dio.fetch(original);
              return handler.resolve(response);
            } catch (_) {/* fall through */}
          }
        }
        handler.next(e);
      },
    ));
  }

  // ── 인증 ──────────────────────────────────────────
  Future<void> signup({required String email, required String password, String? nickname}) async {
    await _dio.post('/auth/signup', data: {
      'email': email,
      'password': password,
      if (nickname != null) 'nickname': nickname,
    });
  }

  Future<void> login({required String email, required String password}) async {
    final res = await _dio.post('/auth/login', data: {
      'email': email,
      'password': password,
    });
    final access = res.data['access_token'] as String?;
    final refresh = res.data['refresh_token'] as String?;
    if (access == null) {
      throw Exception('access_token missing in response');
    }
    // 1순위: in-memory에 무조건 저장 (Web에서 secure_storage 실패해도 작동)
    _memAccess = access;
    _memRefresh = refresh;
    // 2순위: secure_storage 시도 (실패는 무시)
    try {
      await _storage.write(key: _kAccess, value: access);
      if (refresh != null) await _storage.write(key: _kRefresh, value: refresh);
    } catch (_) {/* fall through */}
  }

  Future<void> logout() async {
    try {
      await _dio.post('/auth/logout');
    } finally {
      _memAccess = null;
      _memRefresh = null;
      try {
        await _storage.delete(key: _kAccess);
        await _storage.delete(key: _kRefresh);
      } catch (_) {}
    }
  }

  Future<bool> _refreshToken() async {
    try {
      final refresh = await _storage.read(key: _kRefresh);
      if (refresh == null) return false;
      final res = await Dio().post(
        '${_dio.options.baseUrl}/auth/refresh',
        data: {'refresh_token': refresh},
      );
      await _storage.write(key: _kAccess, value: res.data['access_token']);
      return true;
    } catch (_) {
      return false;
    }
  }

  // ── 검색 ──────────────────────────────────────────
  Future<SearchResult> search({
    required String q,
    int? year,
    int? month,
    String? genre,
    String? mood,
    String? artist,
    String? album,
    int limit = 20,
    int offset = 0,
  }) async {
    final res = await _dio.get('/search', queryParameters: {
      'q': q,
      if (year != null) 'year': year,
      if (month != null) 'month': month,
      if (genre != null) 'genre': genre,
      if (mood != null) 'mood': mood,
      if (artist != null) 'artist': artist,
      if (album != null) 'album': album,
      'limit': limit,
      'offset': offset,
    });
    return SearchResult.fromJson(res.data);
  }

  Future<AutocompleteResult> autocomplete({required String prefix, int limit = 10}) async {
    final res = await _dio.get('/autocomplete', queryParameters: {
      'prefix': prefix,
      'limit': limit,
    });
    return AutocompleteResult.fromJson(res.data);
  }

  Future<SearchResult> explore({required String nodeId, int depth = 1, String? relation}) async {
    final res = await _dio.get('/explore', queryParameters: {
      'node_id': nodeId,
      'depth': depth,
      if (relation != null) 'relation': relation,
    });
    return SearchResult.fromJson(res.data);
  }

  // ── 곡 상세 (KG 풀 메타+가사문장+감정분포) ────────
  Future<SongDetail> getSongDetail(String songId) async {
    final res = await _dio.get('/songs/${Uri.encodeComponent(songId)}');
    return SongDetail.fromJson(res.data);
  }

  // ── 검색 추론 (오타 교정 + 연관 검색어) ───────────
  Future<SuggestResult> suggest(String q, {int k = 5}) async {
    final res = await _dio.get('/suggest', queryParameters: {'q': q, 'k': k});
    return SuggestResult.fromJson(res.data);
  }

  // ── 홈 5섹션 (KG 기반) ──────────────────────────
  Future<Map<String, dynamic>> homeSections({int perSection = 8}) async {
    final res = await _dio.get('/home/sections', queryParameters: {'per_section': perSection});
    return res.data as Map<String, dynamic>;
  }

  // ── 인기 검색어 ──────────────────────────────────
  Future<Map<String, List<String>>> popular({int limitSongs = 6}) async {
    final res = await _dio.get('/popular', queryParameters: {'limit_songs': limitSongs});
    final m = res.data as Map<String, dynamic>;
    return {
      'songs': List<String>.from(m['songs'] ?? []),
      'artists': List<String>.from(m['artists'] ?? []),
      'moods': List<String>.from(m['moods'] ?? []),
    };
  }

  // ── 내 정보 ──────────────────────────────────────
  Future<Map<String, dynamic>> me() async {
    final res = await _dio.get('/me');
    return res.data as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> updateMe({
    String? nickname, String? password, String? avatarUrl,
  }) async {
    final body = <String, dynamic>{};
    if (nickname != null) body['nickname'] = nickname;
    if (password != null) body['password'] = password;
    if (avatarUrl != null) body['avatar_url'] = avatarUrl;
    final res = await _dio.patch('/me', data: body);
    return res.data as Map<String, dynamic>;
  }

  // ── 소셜: 팔로우 / 스토리 ─────────────────────────
  Future<List<Map<String, dynamic>>> searchUsers(String q, {int limit = 20}) async {
    final res = await _dio.get('/users/search', queryParameters: {'q': q, 'limit': limit});
    return List<Map<String, dynamic>>.from(res.data['items'] ?? []);
  }

  Future<Map<String, dynamic>> userProfile(int userId) async {
    final res = await _dio.get('/users/$userId');
    return res.data as Map<String, dynamic>;
  }

  Future<void> followUser(int userId) async {
    await _dio.post('/follow/$userId');
  }

  Future<void> unfollowUser(int userId) async {
    await _dio.delete('/follow/$userId');
  }

  Future<List<Map<String, dynamic>>> myFollowers() async {
    final res = await _dio.get('/me/followers');
    return List<Map<String, dynamic>>.from(res.data['items'] ?? []);
  }

  Future<List<Map<String, dynamic>>> myFollowings() async {
    final res = await _dio.get('/me/followings');
    return List<Map<String, dynamic>>.from(res.data['items'] ?? []);
  }

  Future<Map<String, dynamic>> postStory({required String songId, String message = ''}) async {
    final res = await _dio.post('/stories', data: {'song_id': songId, 'message': message});
    return res.data as Map<String, dynamic>;
  }

  Future<List<Map<String, dynamic>>> storiesFeed({int hours = 24}) async {
    final res = await _dio.get('/stories/feed', queryParameters: {'hours': hours});
    return List<Map<String, dynamic>>.from(res.data['items'] ?? []);
  }

  // ── 앨범 / 아티스트 (KG) ──────────────────────────
  Future<Map<String, dynamic>> albumDetail(String albumId) async {
    final res = await _dio.get('/album/${Uri.encodeComponent(albumId)}');
    return res.data as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> artistDetail(String artistId) async {
    final res = await _dio.get('/artist/${Uri.encodeComponent(artistId)}');
    return res.data as Map<String, dynamic>;
  }

  // ── 곡 / 플레이리스트 / 즐겨찾기 ─────────────────
  Future<Song> getSong(String songId) async {
    final res = await _dio.get('/songs/${Uri.encodeComponent(songId)}');
    return Song.fromJson(res.data);
  }

  Future<List<Map<String, dynamic>>> listPlaylists() async {
    final res = await _dio.get('/playlists');
    return List<Map<String, dynamic>>.from(res.data['items'] ?? []);
  }

  Future<Map<String, dynamic>> getPlaylist(int pid) async {
    final res = await _dio.get('/playlists/$pid');
    return res.data as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> createPlaylist({
    required String name,
    String description = '',
    String coverUrl = '',
    String emotion = '',
    bool isPublic = false,
  }) async {
    final res = await _dio.post('/playlists', data: {
      'name': name,
      'description': description,
      'cover_url': coverUrl,
      'emotion': emotion,
      'is_public': isPublic,
    });
    return res.data as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> updatePlaylist(int pid, Map<String, dynamic> body) async {
    final res = await _dio.patch('/playlists/$pid', data: body);
    return res.data as Map<String, dynamic>;
  }

  Future<void> deletePlaylist(int pid) async {
    await _dio.delete('/playlists/$pid');
  }

  Future<void> addSongToPlaylist(int playlistId, String songId) async {
    await _dio.post('/playlists/$playlistId/songs', data: {'song_id': songId});
  }

  Future<List<SongSummary>> listFavorites() async {
    final res = await _dio.get('/favorites');
    final items = List<Map<String, dynamic>>.from(res.data ?? []);
    return items.map(SongSummary.fromJson).toList();
  }

  Future<bool> isFavorite(String songId) async {
    try {
      final res = await _dio.get('/favorites/check/${Uri.encodeComponent(songId)}');
      return res.data['is_favorite'] == true;
    } catch (_) {
      return false;
    }
  }

  Future<void> addFavorite(String songId) async {
    await _dio.post('/favorites/${Uri.encodeComponent(songId)}');
  }

  Future<void> removeFavorite(String songId) async {
    await _dio.delete('/favorites/${Uri.encodeComponent(songId)}');
  }

  Future<bool> healthz() async {
    try {
      final res = await Dio().get('${_dio.options.baseUrl.replaceFirst('/v1', '')}/healthz');
      return res.statusCode == 200;
    } catch (_) {
      return false;
    }
  }
}
