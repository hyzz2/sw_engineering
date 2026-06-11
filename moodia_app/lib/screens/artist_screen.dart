import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../api/api_client.dart';
import '../routes/route_paths.dart';
import '../theme/app_colors.dart';
import '../theme/app_typography.dart';

class ArtistScreen extends StatefulWidget {
  const ArtistScreen({super.key, required this.artistId});
  final String artistId;
  @override
  State<ArtistScreen> createState() => _ArtistScreenState();
}

class _ArtistScreenState extends State<ArtistScreen> {
  late final ApiClient _api = ApiClient(baseUrl: kIsWeb ? '${Uri.base.origin}/v1' : 'http://localhost:8080/v1');
  Map<String, dynamic>? _data;
  bool _loading = true;
  String? _error;

  @override
  void initState() { super.initState(); _load(); }

  Future<void> _load() async {
    try {
      final d = await _api.artistDetail(widget.artistId);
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
    final albums = (d?['albums'] as List?)?.cast<Map<String, dynamic>>() ?? [];
    return Scaffold(
      appBar: AppBar(
        title: Text(d?['name']?.toString() ?? '아티스트'),
        leading: BackButton(onPressed: () => context.canPop() ? context.pop() : context.go(RoutePaths.home)),
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(child: Text('로드 실패: $_error'))
              : DefaultTabController(
                  length: 2,
                  child: NestedScrollView(
                    headerSliverBuilder: (_, __) => [
                      SliverToBoxAdapter(child: _Header(name: d?['name']?.toString() ?? '',
                          songCount: songs.length, albumCount: albums.length, albums: albums)),
                      const SliverToBoxAdapter(child: TabBar(
                        labelColor: AppColors.brandPink,
                        indicatorColor: AppColors.brandPink,
                        tabs: [Tab(text: '곡'), Tab(text: '앨범')],
                      )),
                    ],
                    body: TabBarView(
                      children: [
                        _SongsTab(songs: songs, absUrl: _absUrl),
                        _AlbumsGrid(albums: albums, absUrl: _absUrl),
                      ],
                    ),
                  ),
                ),
    );
  }
}

class _Header extends StatelessWidget {
  const _Header({required this.name, required this.songCount, required this.albumCount, required this.albums});
  final String name;
  final int songCount;
  final int albumCount;
  final List<Map<String, dynamic>> albums;

  @override
  Widget build(BuildContext context) {
    final repCover = albums.cast<Map<String, dynamic>?>().firstWhere(
      (a) => (a?['cover_url'] ?? '').toString().isNotEmpty,
      orElse: () => null,
    );
    final cover = repCover?['cover_url']?.toString();
    return Padding(
      padding: const EdgeInsets.all(20),
      child: Column(
        children: [
          ClipOval(
            child: SizedBox(
              width: 120, height: 120,
              child: cover != null
                  ? Image.network(cover.startsWith('http') ? cover : '${Uri.base.origin}$cover',
                      fit: BoxFit.cover, errorBuilder: (_, __, ___) => _ph())
                  : _ph(),
            ),
          ),
          const SizedBox(height: 12),
          Text(name, style: TextStyle(fontSize: AppTypography.titleLarge, fontWeight: AppTypography.bold)),
          const SizedBox(height: 4),
          Text('곡 $songCount · 앨범 $albumCount', style: const TextStyle(color: Colors.black54)),
        ],
      ),
    );
  }

  Widget _ph() => Container(
      color: AppColors.brandPink.withOpacity(0.15),
      child: const Icon(Icons.person, size: 60, color: AppColors.brandPink));
}

class _SongsTab extends StatelessWidget {
  const _SongsTab({required this.songs, required this.absUrl});
  final List<Map<String, dynamic>> songs;
  final String Function(String) absUrl;
  @override
  Widget build(BuildContext context) {
    if (songs.isEmpty) return const Center(child: Text('곡 없음'));
    return ListView(
      children: songs.map((s) => ListTile(
            leading: ClipRRect(
              borderRadius: BorderRadius.circular(6),
              child: SizedBox(
                width: 44, height: 44,
                child: (s['cover_url'] ?? '').toString().isNotEmpty
                    ? Image.network(absUrl(s['cover_url']), fit: BoxFit.cover,
                        errorBuilder: (_, __, ___) => _ph())
                    : _ph(),
              ),
            ),
            title: Text(s['title']?.toString() ?? ''),
            subtitle: Text([if (s['mood'] != null) s['mood'], if (s['year'] != null) '${s['year']}']
                .whereType<String>().join(' · '), style: const TextStyle(fontSize: 12)),
            trailing: const Icon(Icons.chevron_right),
            onTap: () => context.go(RoutePaths.songDetailOf(s['song_id']?.toString() ?? '')),
          )).toList(),
    );
  }

  Widget _ph() => Container(color: AppColors.brandPink.withOpacity(0.15),
      child: const Icon(Icons.music_note, color: AppColors.brandPink));
}

class _AlbumsGrid extends StatelessWidget {
  const _AlbumsGrid({required this.albums, required this.absUrl});
  final List<Map<String, dynamic>> albums;
  final String Function(String) absUrl;
  @override
  Widget build(BuildContext context) {
    if (albums.isEmpty) return const Center(child: Text('앨범 없음'));
    return GridView.builder(
      padding: const EdgeInsets.all(16),
      gridDelegate: const SliverGridDelegateWithMaxCrossAxisExtent(
        maxCrossAxisExtent: 160, mainAxisSpacing: 12, crossAxisSpacing: 12, childAspectRatio: 0.85,
      ),
      itemCount: albums.length,
      itemBuilder: (_, i) {
        final a = albums[i];
        return InkWell(
          onTap: () => context.go(RoutePaths.albumOf(a['album_id']?.toString() ?? '')),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Expanded(
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(8),
                  child: (a['cover_url'] ?? '').toString().isNotEmpty
                      ? Image.network(absUrl(a['cover_url']), fit: BoxFit.cover,
                          errorBuilder: (_, __, ___) => _ph())
                      : _ph(),
                ),
              ),
              const SizedBox(height: 6),
              Text(a['name']?.toString() ?? '', style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 12),
                  maxLines: 2, overflow: TextOverflow.ellipsis),
            ],
          ),
        );
      },
    );
  }

  Widget _ph() => Container(color: AppColors.brandPink.withOpacity(0.15),
      child: const Icon(Icons.album, color: AppColors.brandPink));
}
