import 'dart:html' as html;

import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../api/api_client.dart';
import '../routes/route_paths.dart';
import '../theme/app_colors.dart';
import '../theme/app_typography.dart';

/// 플레이리스트 — 실 D 백엔드 CRUD + 생성 다이얼로그.
class PlaylistScreen extends StatefulWidget {
  const PlaylistScreen({super.key});
  @override
  State<PlaylistScreen> createState() => _PlaylistScreenState();
}

class _PlaylistScreenState extends State<PlaylistScreen> {
  late final ApiClient _api;
  List<Map<String, dynamic>> _items = [];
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
      final list = await _api.listPlaylists();
      if (!mounted) return;
      setState(() {
        _items = list;
        _loading = false;
        _error = null;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() { _loading = false; _error = '$e'; });
    }
  }

  Future<void> _showCreate() async {
    final created = await showDialog<bool>(
      context: context,
      builder: (_) => _CreatePlaylistDialog(api: _api),
    );
    if (created == true) _load();
  }

  Future<void> _showDetail(Map<String, dynamic> p) async {
    await showDialog(context: context, builder: (_) => _PlaylistDetailDialog(playlist: p, api: _api));
  }

  Future<void> _delete(int pid) async {
    try {
      await _api.deletePlaylist(pid);
      _load();
    } catch (_) {}
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('플레이리스트'),
        actions: [IconButton(icon: const Icon(Icons.add), onPressed: _showCreate)],
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(child: Text('로드 실패: $_error'))
              : _items.isEmpty
                  ? Center(
                      child: Column(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Icon(Icons.queue_music_outlined, size: 64, color: AppColors.grey400),
                          const SizedBox(height: 12),
                          const Text('아직 플레이리스트가 없습니다'),
                          const SizedBox(height: 16),
                          ElevatedButton.icon(
                            onPressed: _showCreate,
                            icon: const Icon(Icons.add),
                            label: const Text('새로 만들기'),
                          ),
                        ],
                      ),
                    )
                  : ListView.builder(
                      padding: const EdgeInsets.all(16),
                      itemCount: _items.length,
                      itemBuilder: (_, i) {
                        final p = _items[i];
                        final pid = (p['id'] ?? 0) as int;
                        return Card(
                          margin: const EdgeInsets.only(bottom: 12),
                          child: ListTile(
                            contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                            leading: ClipRRect(
                              borderRadius: BorderRadius.circular(8),
                              child: SizedBox(
                                width: 56, height: 56,
                                child: (p['cover_url'] ?? '').toString().isNotEmpty
                                    ? Image.network(p['cover_url'].toString(), fit: BoxFit.cover,
                                        errorBuilder: (_, __, ___) => _ph())
                                    : _ph(),
                              ),
                            ),
                            title: Text(p['name']?.toString() ?? '',
                                style: TextStyle(fontWeight: AppTypography.semiBold)),
                            subtitle: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  '${(p['song_ids'] as List?)?.length ?? 0}곡 · ${(p['is_public'] ?? false) ? '공개' : '비공개'}'
                                  '${(p['emotion'] ?? '').toString().isNotEmpty ? ' · ${p['emotion']}' : ''}',
                                  style: const TextStyle(fontSize: 12),
                                ),
                                if ((p['description'] ?? '').toString().isNotEmpty)
                                  Padding(
                                    padding: const EdgeInsets.only(top: 2),
                                    child: Text(p['description'].toString(),
                                        maxLines: 1, overflow: TextOverflow.ellipsis,
                                        style: const TextStyle(fontSize: 11, color: Colors.black54)),
                                  ),
                              ],
                            ),
                            trailing: PopupMenuButton<String>(
                              onSelected: (v) { if (v == 'delete') _delete(pid); },
                              itemBuilder: (_) => const [PopupMenuItem(value: 'delete', child: Text('삭제'))],
                            ),
                            onTap: () => _showDetail(p),
                          ),
                        );
                      },
                    ),
      bottomNavigationBar: BottomNavigationBar(
        currentIndex: 2,
        onTap: (i) {
          switch (i) {
            case 0: context.go(RoutePaths.home);
            case 1: context.go(RoutePaths.search);
            case 2: break;
            case 3: context.go(RoutePaths.mypage);
          }
        },
        items: const [
          BottomNavigationBarItem(icon: Icon(Icons.home_outlined), label: '홈'),
          BottomNavigationBarItem(icon: Icon(Icons.search), label: '검색'),
          BottomNavigationBarItem(icon: Icon(Icons.queue_music_outlined), label: '플레이리스트'),
          BottomNavigationBarItem(icon: Icon(Icons.person_outline), label: '마이페이지'),
        ],
      ),
    );
  }

  Widget _ph() => Container(
        decoration: const BoxDecoration(gradient: AppColors.brandGradient),
        child: const Icon(Icons.queue_music, color: AppColors.white),
      );
}

class _CreatePlaylistDialog extends StatefulWidget {
  const _CreatePlaylistDialog({required this.api});
  final ApiClient api;
  @override
  State<_CreatePlaylistDialog> createState() => _CreatePlaylistDialogState();
}

class _CreatePlaylistDialogState extends State<_CreatePlaylistDialog> {
  final _name = TextEditingController();
  final _desc = TextEditingController();
  String _coverDataUrl = '';  // base64 dataURL or http(s) URL
  final Set<String> _emotions = {};  // 다중 선택
  bool _public = false;
  bool _loading = false;
  String? _error;
  static const _allEmotions = ['기쁨', '슬픔', '분노', '불안', '상처', '당황'];

  @override
  void dispose() { _name.dispose(); _desc.dispose(); super.dispose(); }

  Future<void> _pickImage() async {
    if (!kIsWeb) return;
    final input = html.FileUploadInputElement()..accept = 'image/*';
    input.click();
    input.onChange.listen((_) {
      if (input.files == null || input.files!.isEmpty) return;
      final file = input.files!.first;
      if (file.size > 2 * 1024 * 1024) {
        setState(() => _error = '이미지가 2MB를 초과합니다');
        return;
      }
      final reader = html.FileReader()..readAsDataUrl(file);
      reader.onLoad.listen((_) {
        if (!mounted) return;
        setState(() { _coverDataUrl = reader.result as String; _error = null; });
      });
    });
  }

  Future<void> _submit() async {
    if (_name.text.trim().isEmpty) {
      setState(() => _error = '제목을 입력하세요');
      return;
    }
    setState(() => _loading = true);
    try {
      await widget.api.createPlaylist(
        name: _name.text.trim(),
        description: _desc.text.trim(),
        coverUrl: _coverDataUrl,
        emotion: _emotions.join(', '),  // 다중 → 콤마 구분
        isPublic: _public,
      );
      if (mounted) Navigator.of(context).pop(true);
    } catch (e) {
      setState(() {
        final s = e.toString();
        _error = s.contains('401') ? '로그인 후 다시 시도하세요' : '생성 실패: $s';
        _loading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: const Text('새 플레이리스트'),
      content: SizedBox(
        width: 420,
        child: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              TextField(controller: _name, decoration: const InputDecoration(labelText: '제목 *', border: OutlineInputBorder())),
              const SizedBox(height: 12),
              // 파일 업로드 (URL 입력 대신)
              const Text('커버 이미지', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 12)),
              const SizedBox(height: 6),
              Row(
                children: [
                  ClipRRect(
                    borderRadius: BorderRadius.circular(8),
                    child: Container(
                      width: 80, height: 80,
                      color: Colors.grey.withOpacity(0.15),
                      child: _coverDataUrl.isNotEmpty
                          ? Image.network(_coverDataUrl, fit: BoxFit.cover,
                              errorBuilder: (_, __, ___) => const Icon(Icons.broken_image))
                          : const Icon(Icons.image_outlined, size: 32, color: Colors.grey),
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: OutlinedButton.icon(
                      onPressed: _pickImage,
                      icon: const Icon(Icons.upload_file, size: 18),
                      label: const Text('갤러리에서 선택'),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              TextField(controller: _desc, maxLines: 3,
                  decoration: const InputDecoration(labelText: '설명', border: OutlineInputBorder())),
              const SizedBox(height: 12),
              const Text('감정 캡션 (다중 선택)', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 12)),
              const SizedBox(height: 6),
              Wrap(
                spacing: 6,
                children: _allEmotions.map((e) => FilterChip(
                  label: Text(e),
                  selected: _emotions.contains(e),
                  onSelected: (sel) => setState(() {
                    if (sel) { _emotions.add(e); } else { _emotions.remove(e); }
                  }),
                  selectedColor: AppColors.brandPink.withOpacity(0.2),
                  checkmarkColor: AppColors.brandPink,
                )).toList(),
              ),
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: const Text('공개'),
                value: _public,
                onChanged: (v) => setState(() => _public = v),
              ),
              if (_error != null) Text(_error!, style: const TextStyle(color: AppColors.brandPink)),
            ],
          ),
        ),
      ),
      actions: [
        TextButton(onPressed: _loading ? null : () => Navigator.of(context).pop(false), child: const Text('취소')),
        ElevatedButton(onPressed: _loading ? null : _submit,
            child: _loading ? const SizedBox(width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2)) : const Text('생성')),
      ],
    );
  }
}

class _PlaylistDetailDialog extends StatefulWidget {
  const _PlaylistDetailDialog({required this.playlist, required this.api});
  final Map<String, dynamic> playlist;
  final ApiClient api;
  @override
  State<_PlaylistDetailDialog> createState() => _PlaylistDetailDialogState();
}

class _PlaylistDetailDialogState extends State<_PlaylistDetailDialog> {
  List<Map<String, dynamic>> _songs = [];
  bool _loading = true;

  static String _absUrl(String url) =>
      url.startsWith('http') ? url : (kIsWeb ? '${Uri.base.origin}$url' : 'http://localhost:8080$url');

  @override
  void initState() {
    super.initState();
    _loadSongs();
  }

  Future<void> _loadSongs() async {
    final ids = ((widget.playlist['song_ids'] as List?) ?? []).map((e) => e.toString()).toList();
    final loaded = <Map<String, dynamic>>[];
    for (final id in ids) {
      try {
        final s = await widget.api.getSongDetail(id);
        loaded.add({
          'song_id': s.songId, 'title': s.title,
          'artist': s.artist, 'cover_url': s.coverUrl,
        });
      } catch (_) {
        loaded.add({'song_id': id, 'title': '(로드 실패) $id', 'artist': '', 'cover_url': null});
      }
    }
    if (!mounted) return;
    setState(() { _songs = loaded; _loading = false; });
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final onSurface = theme.colorScheme.onSurface;
    final p = widget.playlist;
    return AlertDialog(
      title: Text(p['name']?.toString() ?? ''),
      content: SizedBox(
        width: 400,
        child: SingleChildScrollView(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            mainAxisSize: MainAxisSize.min,
            children: [
              if ((p['cover_url'] ?? '').toString().isNotEmpty)
                Center(
                  child: ClipRRect(
                    borderRadius: BorderRadius.circular(8),
                    child: Image.network(p['cover_url'].toString(),
                        width: 180, height: 180, fit: BoxFit.cover,
                        errorBuilder: (_, __, ___) => const SizedBox.shrink()),
                  ),
                ),
              const SizedBox(height: 12),
              if ((p['emotion'] ?? '').toString().isNotEmpty)
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                  decoration: BoxDecoration(
                    color: AppColors.brandPink.withOpacity(0.15),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Text('감정: ${p['emotion']}',
                      style: const TextStyle(color: AppColors.brandPink, fontWeight: FontWeight.w600)),
                ),
              const SizedBox(height: 8),
              if ((p['description'] ?? '').toString().isNotEmpty)
                Text(p['description'].toString(),
                    style: TextStyle(color: onSurface.withOpacity(0.85))),
              const SizedBox(height: 12),
              Text('${_songs.length}곡 · ${(p['is_public'] ?? false) ? '공개' : '비공개'}',
                  style: TextStyle(color: onSurface.withOpacity(0.6))),
              const SizedBox(height: 12),
              const Divider(height: 1),
              const SizedBox(height: 8),
              if (_loading)
                const Padding(padding: EdgeInsets.all(16),
                    child: Center(child: CircularProgressIndicator()))
              else if (_songs.isEmpty)
                Padding(
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  child: Text('곡이 없습니다',
                      style: TextStyle(color: onSurface.withOpacity(0.5))),
                )
              else
                ..._songs.map((s) {
                  final cover = s['cover_url']?.toString();
                  final sid = s['song_id']?.toString() ?? '';
                  return InkWell(
                    onTap: sid.isEmpty ? null : () {
                      Navigator.of(context).pop();
                      context.go(RoutePaths.songDetailOf(sid));
                    },
                    child: Padding(
                      padding: const EdgeInsets.symmetric(vertical: 6),
                      child: Row(children: [
                        ClipRRect(
                          borderRadius: BorderRadius.circular(6),
                          child: SizedBox(
                            width: 44, height: 44,
                            child: (cover != null && cover.isNotEmpty)
                                ? Image.network(_absUrl(cover), fit: BoxFit.cover,
                                    errorBuilder: (_, __, ___) => _ph())
                                : _ph(),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(s['title']?.toString() ?? '',
                                maxLines: 1, overflow: TextOverflow.ellipsis,
                                style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 13)),
                            Text(s['artist']?.toString() ?? '',
                                maxLines: 1, overflow: TextOverflow.ellipsis,
                                style: TextStyle(fontSize: 11, color: onSurface.withOpacity(0.6))),
                          ],
                        )),
                        Icon(Icons.chevron_right, color: onSurface.withOpacity(0.4)),
                      ]),
                    ),
                  );
                }),
            ],
          ),
        ),
      ),
      actions: [TextButton(onPressed: () => Navigator.of(context).pop(), child: const Text('닫기'))],
    );
  }

  Widget _ph() => Container(
        decoration: const BoxDecoration(gradient: AppColors.brandGradient),
        child: const Icon(Icons.queue_music, color: AppColors.white, size: 18),
      );
}
