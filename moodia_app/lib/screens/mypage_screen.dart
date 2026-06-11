import 'dart:html' as html;

import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../api/api_client.dart';
import '../routes/route_paths.dart';
import '../theme/app_colors.dart';
import '../theme/app_theme.dart';
import '../theme/app_typography.dart';

class MypageScreen extends ConsumerStatefulWidget {
  const MypageScreen({super.key});
  @override
  ConsumerState<MypageScreen> createState() => _MypageScreenState();
}

class _MypageScreenState extends ConsumerState<MypageScreen> {
  late final ApiClient _api = ApiClient(baseUrl: kIsWeb ? '${Uri.base.origin}/v1' : 'http://localhost:8080/v1');
  String _nickname = '게스트';
  String _avatar = '';
  int _followers = 0;
  int _followings = 0;
  bool _loading = true;

  @override
  void initState() { super.initState(); _load(); }

  Future<void> _load() async {
    try {
      final m = await _api.me();
      List<Map<String, dynamic>> followers = [];
      List<Map<String, dynamic>> followings = [];
      try {
        followers = await _api.myFollowers();
        followings = await _api.myFollowings();
      } catch (_) {}
      if (!mounted) return;
      setState(() {
        _nickname = (m['nickname'] ?? '게스트').toString();
        _avatar = (m['avatar_url'] ?? '').toString();
        _followers = followers.length;
        _followings = followings.length;
        _loading = false;
      });
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _showFollowList(String mode) async {
    try {
      final list = mode == 'followers' ? await _api.myFollowers() : await _api.myFollowings();
      if (!mounted) return;
      showDialog(
        context: context,
        builder: (ctx) => AlertDialog(
          title: Text(mode == 'followers' ? '팔로워' : '팔로잉'),
          content: SizedBox(
            width: 320,
            child: list.isEmpty
                ? const Padding(
                    padding: EdgeInsets.symmetric(vertical: 24),
                    child: Center(child: Text('아직 없습니다')),
                  )
                : ListView.builder(
                    shrinkWrap: true,
                    itemCount: list.length,
                    itemBuilder: (_, i) {
                      final u = list[i];
                      final av = (u['avatar_url'] ?? '').toString();
                      return ListTile(
                        leading: CircleAvatar(
                          backgroundColor: AppColors.brandPink.withOpacity(0.2),
                          backgroundImage: av.isNotEmpty ? NetworkImage(av) : null,
                          child: av.isEmpty ? const Icon(Icons.person, color: AppColors.brandPink) : null,
                        ),
                        title: Text(u['nickname']?.toString() ?? ''),
                      );
                    },
                  ),
          ),
          actions: [TextButton(onPressed: () => Navigator.of(ctx).pop(), child: const Text('닫기'))],
        ),
      );
    } catch (_) {}
  }

  Future<void> _showEdit() async {
    final updated = await showDialog<bool>(
      context: context,
      builder: (_) => _EditProfileDialog(api: _api, nickname: _nickname, avatar: _avatar),
    );
    if (updated == true) _load();
  }

  Future<void> _logout() async {
    try { await _api.logout(); } catch (_) {}
    if (mounted) context.go(RoutePaths.login);
  }

  @override
  Widget build(BuildContext context) {
    final themeMode = ref.watch(themeModeProvider);
    return Scaffold(
      appBar: AppBar(
        title: const Text('마이페이지'),
        leading: BackButton(onPressed: () => context.go(RoutePaths.home)),
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Row(
                children: [
                  Stack(
                    children: [
                      CircleAvatar(
                        radius: 36,
                        backgroundColor: AppColors.brandPink.withOpacity(0.2),
                        backgroundImage: _avatar.isNotEmpty ? NetworkImage(_avatar) : null,
                        child: _avatar.isEmpty
                            ? const Icon(Icons.person, size: 40, color: AppColors.brandPink)
                            : null,
                      ),
                      Positioned(
                        right: -4, bottom: -4,
                        child: Material(
                          color: AppColors.brandPink,
                          shape: const CircleBorder(),
                          child: InkWell(
                            customBorder: const CircleBorder(),
                            onTap: _showEdit,
                            child: const Padding(
                              padding: EdgeInsets.all(6),
                              child: Icon(Icons.edit, color: Colors.white, size: 14),
                            ),
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(width: 16),
                  Expanded(
                    child: _loading
                        ? const SizedBox(height: 24, child: LinearProgressIndicator())
                        : Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(_nickname,
                                  style: TextStyle(fontSize: AppTypography.titleMedium, fontWeight: AppTypography.semiBold)),
                              const SizedBox(height: 6),
                              Row(children: [
                                InkWell(
                                  onTap: () => _showFollowList('followers'),
                                  child: Padding(
                                    padding: const EdgeInsets.all(4),
                                    child: Text('팔로워 $_followers',
                                        style: const TextStyle(color: AppColors.brandPink, fontSize: 12, fontWeight: FontWeight.w600)),
                                  ),
                                ),
                                const SizedBox(width: 8),
                                InkWell(
                                  onTap: () => _showFollowList('followings'),
                                  child: Padding(
                                    padding: const EdgeInsets.all(4),
                                    child: Text('팔로잉 $_followings',
                                        style: const TextStyle(color: AppColors.brandPink, fontSize: 12, fontWeight: FontWeight.w600)),
                                  ),
                                ),
                              ]),
                            ],
                          ),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 16),

          Card(
            child: ListTile(
              leading: Icon(themeMode == ThemeMode.dark ? Icons.dark_mode : Icons.light_mode_outlined,
                  color: AppColors.brandPink),
              title: const Text('다크 모드'),
              trailing: Switch(
                value: themeMode == ThemeMode.dark,
                activeColor: AppColors.brandPink,
                onChanged: (isDark) => ref.read(themeModeProvider.notifier).state =
                    isDark ? ThemeMode.dark : ThemeMode.light,
              ),
            ),
          ),
          const SizedBox(height: 8),

          Card(
            child: Column(
              children: [
                _Tile(icon: Icons.favorite_border, label: '즐겨찾기',
                    onTap: () => context.go(RoutePaths.favorites)),
                const Divider(height: 1),
                _Tile(icon: Icons.queue_music_outlined, label: '플레이리스트',
                    onTap: () => context.go(RoutePaths.playlist)),
              ],
            ),
          ),
          const SizedBox(height: 8),

          Card(
            child: _Tile(icon: Icons.logout, label: '로그아웃',
                iconColor: AppColors.error, onTap: _logout),
          ),
        ],
      ),
      bottomNavigationBar: BottomNavigationBar(
        currentIndex: 3,
        onTap: (i) {
          switch (i) {
            case 0: context.go(RoutePaths.home);
            case 1: context.go(RoutePaths.search);
            case 2: context.go(RoutePaths.playlist);
            case 3: break;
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
}

class _Tile extends StatelessWidget {
  const _Tile({required this.icon, required this.label, required this.onTap, this.iconColor});
  final IconData icon;
  final String label;
  final VoidCallback onTap;
  final Color? iconColor;
  @override
  Widget build(BuildContext context) => ListTile(
        leading: Icon(icon, color: iconColor ?? AppColors.brandPink),
        title: Text(label),
        trailing: const Icon(Icons.chevron_right),
        onTap: onTap,
      );
}

// ── 프로필 수정 다이얼로그 ─────────────────────────────────────────
class _EditProfileDialog extends StatefulWidget {
  const _EditProfileDialog({required this.api, required this.nickname, required this.avatar});
  final ApiClient api;
  final String nickname;
  final String avatar;
  @override
  State<_EditProfileDialog> createState() => _EditProfileDialogState();
}

class _EditProfileDialogState extends State<_EditProfileDialog> {
  late final TextEditingController _nick = TextEditingController(text: widget.nickname);
  final _pwd = TextEditingController();
  final _pwd2 = TextEditingController();
  String _avatar = '';
  bool _busy = false;
  String? _err;

  @override
  void initState() { super.initState(); _avatar = widget.avatar; }

  @override
  void dispose() { _nick.dispose(); _pwd.dispose(); _pwd2.dispose(); super.dispose(); }

  Future<void> _pickImage() async {
    if (!kIsWeb) return;
    final input = html.FileUploadInputElement()..accept = 'image/*';
    input.click();
    input.onChange.listen((_) {
      if (input.files == null || input.files!.isEmpty) return;
      final file = input.files!.first;
      if (file.size > 2 * 1024 * 1024) {
        setState(() => _err = '이미지가 2MB를 초과합니다');
        return;
      }
      final reader = html.FileReader()..readAsDataUrl(file);
      reader.onLoad.listen((_) {
        if (!mounted) return;
        setState(() {
          _avatar = reader.result as String;
          _err = null;
        });
      });
    });
  }

  Future<void> _submit() async {
    if (_pwd.text.isNotEmpty && _pwd.text != _pwd2.text) {
      setState(() => _err = '비밀번호가 일치하지 않습니다');
      return;
    }
    setState(() => _busy = true);
    try {
      await widget.api.updateMe(
        nickname: _nick.text.trim() != widget.nickname ? _nick.text.trim() : null,
        password: _pwd.text.isNotEmpty ? _pwd.text : null,
        avatarUrl: _avatar != widget.avatar ? _avatar : null,
      );
      if (mounted) Navigator.of(context).pop(true);
    } catch (e) {
      setState(() { _err = '수정 실패: $e'; _busy = false; });
    }
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: const Text('정보 수정'),
      content: SizedBox(
        width: 360,
        child: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Center(
                child: Stack(
                  children: [
                    CircleAvatar(
                      radius: 40,
                      backgroundColor: AppColors.brandPink.withOpacity(0.2),
                      backgroundImage: _avatar.isNotEmpty ? NetworkImage(_avatar) : null,
                      child: _avatar.isEmpty
                          ? const Icon(Icons.person, size: 40, color: AppColors.brandPink)
                          : null,
                    ),
                    Positioned(
                      right: -4, bottom: -4,
                      child: Material(
                        color: AppColors.brandPink,
                        shape: const CircleBorder(),
                        child: InkWell(
                          customBorder: const CircleBorder(),
                          onTap: _pickImage,
                          child: const Padding(
                            padding: EdgeInsets.all(8),
                            child: Icon(Icons.camera_alt, color: Colors.white, size: 16),
                          ),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 8),
              const Center(child: Text('이미지 클릭 → 파일 선택', style: TextStyle(fontSize: 11, color: Colors.black54))),
              const SizedBox(height: 16),
              TextField(controller: _nick, decoration: const InputDecoration(labelText: '닉네임 (2~30자)', border: OutlineInputBorder())),
              const SizedBox(height: 12),
              TextField(controller: _pwd, obscureText: true,
                  decoration: const InputDecoration(labelText: '새 비밀번호 (8자 이상, 빈 값 = 변경 안 함)', border: OutlineInputBorder())),
              const SizedBox(height: 12),
              TextField(controller: _pwd2, obscureText: true,
                  decoration: const InputDecoration(labelText: '새 비밀번호 확인', border: OutlineInputBorder())),
              if (_err != null) Padding(
                padding: const EdgeInsets.only(top: 8),
                child: Text(_err!, style: const TextStyle(color: AppColors.brandPink)),
              ),
            ],
          ),
        ),
      ),
      actions: [
        TextButton(onPressed: _busy ? null : () => Navigator.of(context).pop(false), child: const Text('취소')),
        ElevatedButton(onPressed: _busy ? null : _submit,
            child: _busy ? const SizedBox(width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2)) : const Text('저장')),
      ],
    );
  }
}
