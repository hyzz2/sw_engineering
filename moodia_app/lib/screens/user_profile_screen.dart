import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../api/api_client.dart';
import '../routes/route_paths.dart';
import '../theme/app_colors.dart';
import '../theme/app_typography.dart';

class UserProfileScreen extends StatefulWidget {
  const UserProfileScreen({super.key, required this.userId});
  final int userId;
  @override
  State<UserProfileScreen> createState() => _UserProfileScreenState();
}

class _UserProfileScreenState extends State<UserProfileScreen> {
  late final ApiClient _api = ApiClient(
      baseUrl: kIsWeb ? '${Uri.base.origin}/v1' : 'http://localhost:8080/v1');
  Map<String, dynamic>? _profile;
  bool _loading = true;
  bool _busy = false;

  @override
  void initState() { super.initState(); _load(); }

  Future<void> _load() async {
    try {
      final p = await _api.userProfile(widget.userId);
      if (!mounted) return;
      setState(() { _profile = p; _loading = false; });
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _toggleFollow() async {
    if (_busy || _profile == null) return;
    setState(() => _busy = true);
    final isFollowing = _profile!['is_following'] == true;
    try {
      if (isFollowing) {
        await _api.unfollowUser(widget.userId);
      } else {
        await _api.followUser(widget.userId);
      }
      _load();
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(
        backgroundColor: AppColors.brandPink,
        content: Text(e.toString().contains('401') ? '로그인 필요' : '실패: $e'),
      ));
      setState(() => _busy = false);
    }
  }

  static String _absUrl(String url) =>
      url.startsWith('http') ? url : (kIsWeb ? '${Uri.base.origin}$url' : 'http://localhost:8080$url');

  @override
  Widget build(BuildContext context) {
    final p = _profile;
    return Scaffold(
      appBar: AppBar(
        title: Text(p?['nickname']?.toString() ?? '프로필'),
        leading: BackButton(onPressed: () => context.canPop() ? context.pop() : context.go(RoutePaths.home)),
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : p == null
              ? const Center(child: Text('사용자 정보를 불러올 수 없습니다'))
              : ListView(
                  padding: const EdgeInsets.all(16),
                  children: [
                    // 프로필 헤더
                    Card(
                      child: Padding(
                        padding: const EdgeInsets.all(16),
                        child: Column(
                          children: [
                            CircleAvatar(
                              radius: 44,
                              backgroundColor: AppColors.brandPink.withOpacity(0.2),
                              backgroundImage: (p['avatar_url'] ?? '').toString().isNotEmpty
                                  ? NetworkImage(p['avatar_url']) : null,
                              child: (p['avatar_url'] ?? '').toString().isEmpty
                                  ? const Icon(Icons.person, size: 44, color: AppColors.brandPink) : null,
                            ),
                            const SizedBox(height: 12),
                            Text(p['nickname']?.toString() ?? '',
                                style: TextStyle(fontSize: AppTypography.titleLarge, fontWeight: AppTypography.bold)),
                            const SizedBox(height: 8),
                            Row(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                _stat('팔로워', p['followers'] ?? 0),
                                const SizedBox(width: 24),
                                _stat('팔로잉', p['followings'] ?? 0),
                              ],
                            ),
                            if (p['is_self'] != true) ...[
                              const SizedBox(height: 12),
                              SizedBox(
                                width: 200,
                                child: ElevatedButton(
                                  onPressed: _busy ? null : _toggleFollow,
                                  style: ElevatedButton.styleFrom(
                                    backgroundColor: p['is_following'] == true
                                        ? Colors.grey.shade300 : AppColors.brandPink,
                                    foregroundColor: p['is_following'] == true
                                        ? Colors.black87 : Colors.white,
                                  ),
                                  child: Text(p['is_following'] == true ? '팔로잉' : '팔로우'),
                                ),
                              ),
                            ],
                          ],
                        ),
                      ),
                    ),
                    const SizedBox(height: 16),

                    // 24시간 스토리
                    if ((p['stories'] as List?)?.isNotEmpty == true) ...[
                      _SectionTitle(icon: Icons.auto_stories, label: '스토리 (24시간)'),
                      const SizedBox(height: 8),
                      SizedBox(
                        height: 110,
                        child: ListView.separated(
                          scrollDirection: Axis.horizontal,
                          itemCount: (p['stories'] as List).length,
                          separatorBuilder: (_, __) => const SizedBox(width: 12),
                          itemBuilder: (_, i) {
                            final s = (p['stories'] as List)[i] as Map<String, dynamic>;
                            final cover = s['cover_url'] as String?;
                            return InkWell(
                              onTap: () {
                                final sid = s['song_id']?.toString() ?? '';
                                if (sid.isNotEmpty) context.go(RoutePaths.songDetailOf(sid));
                              },
                              child: SizedBox(
                                width: 80,
                                child: Column(
                                  children: [
                                    Container(
                                      width: 70, height: 70,
                                      padding: const EdgeInsets.all(2),
                                      decoration: const BoxDecoration(
                                        shape: BoxShape.circle,
                                        gradient: LinearGradient(colors: [
                                          AppColors.brandPink, AppColors.brandOrange, AppColors.brandYellow,
                                        ]),
                                      ),
                                      child: ClipOval(
                                        child: Container(
                                          color: Colors.white,
                                          padding: const EdgeInsets.all(2),
                                          child: ClipOval(
                                            child: cover != null
                                                ? Image.network(_absUrl(cover), fit: BoxFit.cover,
                                                    errorBuilder: (_, __, ___) => const Icon(Icons.music_note))
                                                : const Icon(Icons.music_note),
                                          ),
                                        ),
                                      ),
                                    ),
                                    const SizedBox(height: 4),
                                    Text(s['song_title']?.toString() ?? '',
                                        maxLines: 1, overflow: TextOverflow.ellipsis,
                                        style: const TextStyle(fontSize: 10)),
                                  ],
                                ),
                              ),
                            );
                          },
                        ),
                      ),
                      const SizedBox(height: 16),
                    ],

                    // 공개 플레이리스트
                    _SectionTitle(icon: Icons.queue_music, label: '공개 플레이리스트'),
                    const SizedBox(height: 8),
                    if ((p['public_playlists'] as List?)?.isEmpty ?? true)
                      const Padding(
                        padding: EdgeInsets.symmetric(vertical: 16),
                        child: Center(child: Text('공개된 플레이리스트가 없습니다',
                            style: TextStyle(color: Colors.black54))),
                      )
                    else
                      ...(p['public_playlists'] as List).map((pl) {
                        final m = pl as Map<String, dynamic>;
                        return Card(
                          margin: const EdgeInsets.only(bottom: 8),
                          child: ListTile(
                            leading: ClipRRect(
                              borderRadius: BorderRadius.circular(8),
                              child: SizedBox(
                                width: 48, height: 48,
                                child: (m['cover_url'] ?? '').toString().isNotEmpty
                                    ? Image.network(m['cover_url'].toString(), fit: BoxFit.cover,
                                        errorBuilder: (_, __, ___) => _ph())
                                    : _ph(),
                              ),
                            ),
                            title: Text(m['name']?.toString() ?? ''),
                            subtitle: Text('${(m['song_ids'] as List?)?.length ?? 0}곡'
                                '${(m['emotion'] ?? '').toString().isNotEmpty ? ' · ${m['emotion']}' : ''}'),
                          ),
                        );
                      }),
                  ],
                ),
    );
  }

  Widget _stat(String label, dynamic count) => Column(
        children: [
          Text('$count', style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
          Text(label, style: const TextStyle(fontSize: 11, color: Colors.black54)),
        ],
      );

  Widget _ph() => Container(
        decoration: const BoxDecoration(gradient: AppColors.brandGradient),
        child: const Icon(Icons.queue_music, color: Colors.white),
      );
}

class _SectionTitle extends StatelessWidget {
  const _SectionTitle({required this.icon, required this.label});
  final IconData icon;
  final String label;
  @override
  Widget build(BuildContext context) => Row(children: [
        Icon(icon, color: AppColors.brandPink, size: 18),
        const SizedBox(width: 6),
        Text(label, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 14)),
      ]);
}
