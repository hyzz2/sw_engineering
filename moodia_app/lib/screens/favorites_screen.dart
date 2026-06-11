import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../api/api_client.dart';
import '../api/models.dart';
import '../routes/route_paths.dart';
import '../theme/app_colors.dart';

class FavoritesScreen extends StatefulWidget {
  const FavoritesScreen({super.key});
  @override
  State<FavoritesScreen> createState() => _FavoritesScreenState();
}

class _FavoritesScreenState extends State<FavoritesScreen> {
  late final ApiClient _api;
  List<SongSummary> _favs = [];
  bool _loading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _api = ApiClient(baseUrl: kIsWeb ? '${Uri.base.origin}/v1' : 'http://localhost:8080/v1');
    _load();
  }

  Future<void> _load() async {
    try {
      final res = await _api.listFavorites();
      if (!mounted) return;
      setState(() { _favs = res; _loading = false; });
    } catch (e) {
      if (!mounted) return;
      setState(() { _error = '$e'; _loading = false; });
    }
  }

  static String _absUrl(String url) =>
      url.startsWith('http') ? url : (kIsWeb ? '${Uri.base.origin}$url' : 'http://localhost:8080$url');

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('즐겨찾기'),
        leading: BackButton(onPressed: () => context.go(RoutePaths.mypage)),
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(child: Text('로드 실패: $_error'))
              : _favs.isEmpty
                  ? Center(
                      child: Column(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Icon(Icons.favorite_border, size: 64, color: AppColors.grey400),
                          const SizedBox(height: 12),
                          const Text('아직 즐겨찾은 곡이 없습니다'),
                        ],
                      ),
                    )
                  : ListView.builder(
                      padding: const EdgeInsets.all(16),
                      itemCount: _favs.length,
                      itemBuilder: (_, i) {
                        final s = _favs[i];
                        return Card(
                          margin: const EdgeInsets.only(bottom: 8),
                          child: ListTile(
                            leading: ClipRRect(
                              borderRadius: BorderRadius.circular(8),
                              child: SizedBox(
                                width: 48, height: 48,
                                child: s.coverUrl != null
                                    ? Image.network(_absUrl(s.coverUrl!), fit: BoxFit.cover,
                                        errorBuilder: (_, __, ___) => _ph())
                                    : _ph(),
                              ),
                            ),
                            title: Text(s.title, maxLines: 1, overflow: TextOverflow.ellipsis),
                            subtitle: Text(
                              [s.artist, if (s.year != null) '${s.year}', if (s.mood != null) s.mood]
                                  .whereType<String>().join(' · '),
                              style: const TextStyle(fontSize: 12),
                            ),
                            trailing: const Icon(Icons.chevron_right),
                            onTap: () => context.go(RoutePaths.songDetailOf(s.songId)),
                          ),
                        );
                      },
                    ),
    );
  }

  Widget _ph() => Container(
        color: AppColors.brandPink.withOpacity(0.15),
        child: const Icon(Icons.music_note, color: AppColors.brandPink),
      );
}
