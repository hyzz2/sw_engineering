import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../api/api_client.dart';
import '../routes/route_paths.dart';
import '../theme/app_colors.dart';
import '../theme/app_typography.dart';

class AlbumScreen extends StatefulWidget {
  const AlbumScreen({super.key, required this.albumId});
  final String albumId;
  @override
  State<AlbumScreen> createState() => _AlbumScreenState();
}

class _AlbumScreenState extends State<AlbumScreen> {
  late final ApiClient _api = ApiClient(baseUrl: kIsWeb ? '${Uri.base.origin}/v1' : 'http://localhost:8080/v1');
  Map<String, dynamic>? _data;
  bool _loading = true;
  String? _error;

  @override
  void initState() { super.initState(); _load(); }

  Future<void> _load() async {
    try {
      final d = await _api.albumDetail(widget.albumId);
      if (!mounted) return;
      setState(() { _data = d; _loading = false; });
    } catch (e) {
      if (!mounted) return;
      setState(() { _error = '$e'; _loading = false; });
    }
  }

  static String _absUrl(String url) =>
      url.startsWith('http') ? url : (kIsWeb ? '${Uri.base.origin}$url' : 'http://localhost:8080$url');

  @override
  Widget build(BuildContext context) {
    final d = _data;
    final songs = (d?['songs'] as List?)?.cast<Map<String, dynamic>>() ?? [];
    return Scaffold(
      appBar: AppBar(
        title: Text(d?['name']?.toString() ?? '앨범'),
        leading: BackButton(onPressed: () => context.canPop() ? context.pop() : context.go(RoutePaths.home)),
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(child: Text('로드 실패: $_error'))
              : ListView(
                  padding: const EdgeInsets.all(16),
                  children: [
                    Center(
                      child: ClipRRect(
                        borderRadius: BorderRadius.circular(12),
                        child: SizedBox(
                          width: 200, height: 200,
                          child: (d?['cover_url'] ?? '').toString().isNotEmpty
                              ? Image.network(_absUrl(d!['cover_url']), fit: BoxFit.cover,
                                  errorBuilder: (_, __, ___) => _ph())
                              : _ph(),
                        ),
                      ),
                    ),
                    const SizedBox(height: 12),
                    Center(
                      child: Text(d?['name']?.toString() ?? '',
                          style: TextStyle(fontSize: AppTypography.titleLarge, fontWeight: AppTypography.bold)),
                    ),
                    Center(child: Text('${songs.length}곡', style: const TextStyle(color: Colors.black54))),
                    const SizedBox(height: 16),
                    const Divider(),
                    ...songs.map((s) => ListTile(
                          leading: ClipRRect(
                            borderRadius: BorderRadius.circular(6),
                            child: SizedBox(
                              width: 44, height: 44,
                              child: (s['cover_url'] ?? '').toString().isNotEmpty
                                  ? Image.network(_absUrl(s['cover_url']), fit: BoxFit.cover,
                                      errorBuilder: (_, __, ___) => _phSmall())
                                  : _phSmall(),
                            ),
                          ),
                          title: Text(s['title']?.toString() ?? ''),
                          subtitle: Text(
                            [s['artist'], if (s['mood'] != null) s['mood'], if (s['year'] != null) '${s['year']}']
                                .whereType<String>().join(' · '),
                            style: const TextStyle(fontSize: 12),
                          ),
                          trailing: const Icon(Icons.chevron_right),
                          onTap: () => context.go(RoutePaths.songDetailOf(s['song_id']?.toString() ?? '')),
                        )),
                  ],
                ),
    );
  }

  Widget _ph() => Container(color: AppColors.brandPink.withOpacity(0.15),
      child: const Icon(Icons.album, size: 80, color: AppColors.brandPink));
  Widget _phSmall() => Container(color: AppColors.brandPink.withOpacity(0.15),
      child: const Icon(Icons.music_note, color: AppColors.brandPink));
}
