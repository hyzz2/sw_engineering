import 'dart:async';

import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../api/api_client.dart';
import '../api/models.dart';
import '../routes/route_paths.dart';
import '../theme/app_colors.dart';
import '../theme/app_typography.dart';

/// 검색 화면
/// - 자동완성: GET /v1/autocomplete (300ms debounce)
/// - 검색: GET /v1/search (SongSummary 리스트)
/// - 추론: GET /v1/suggest (오타교정 + 연관 검색어)
class SearchScreen extends StatefulWidget {
  const SearchScreen({super.key});

  @override
  State<SearchScreen> createState() => _SearchScreenState();
}

class _SearchScreenState extends State<SearchScreen> {
  final _ctrl = TextEditingController();
  final _api = ApiClient(baseUrl: _resolveBaseUrl());

  Timer? _debounce;
  List<GraphNode> _autoNodes = [];
  SuggestResult? _suggest;
  SearchResult? _result;
  List<Map<String, dynamic>> _userResults = [];
  final Set<int> _followedIds = {};
  Map<String, List<String>>? _popular;
  bool _loading = false;
  String? _error;

  static String _resolveBaseUrl() =>
      kIsWeb ? '${Uri.base.origin}/v1' : 'http://localhost:8080/v1';

  int? _yearFilter;

  @override
  void initState() {
    super.initState();
    _loadPopular();
    // URL ?q=... + ?year= 자동 검색
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final params = GoRouterState.of(context).uri.queryParameters;
      final q = params['q'];
      final y = int.tryParse(params['year'] ?? '');
      if (y != null) {
        _yearFilter = y;
        _ctrl.text = q ?? '${y}년';
        _search(q ?? '');
      } else if (q != null && q.trim().isNotEmpty) {
        _ctrl.text = q;
        _search(q);
      }
    });
  }

  Future<void> _loadPopular() async {
    try {
      final p = await _api.popular(limitSongs: 6);
      if (mounted) setState(() => _popular = p);
    } catch (_) {/* 인기검색어는 실패해도 무시 */}
  }

  @override
  void dispose() {
    _ctrl.dispose();
    _debounce?.cancel();
    super.dispose();
  }

  void _onChanged(String q) {
    _debounce?.cancel();
    if (q.trim().isEmpty) {
      setState(() {
        _autoNodes = [];
        _suggest = null;
        _result = null;
        _error = null;
      });
      return;
    }
    _debounce = Timer(const Duration(milliseconds: 300), () => _autoAndSuggest(q));
  }

  Future<void> _autoAndSuggest(String prefix) async {
    try {
      final results = await Future.wait([
        _api.autocomplete(prefix: prefix, limit: 8),
        _api.suggest(prefix, k: 5),
        _api.searchUsers(prefix, limit: 8).catchError((_) => <Map<String, dynamic>>[]),
        _api.myFollowings().catchError((_) => <Map<String, dynamic>>[]),
      ]);
      if (!mounted) return;
      final followings = (results[3] as List).cast<Map<String, dynamic>>();
      setState(() {
        _autoNodes = (results[0] as AutocompleteResult).nodes;
        _suggest = results[1] as SuggestResult;
        _userResults = (results[2] as List).cast<Map<String, dynamic>>();
        _followedIds
          ..clear()
          ..addAll(followings.map((u) => (u['id'] ?? 0) as int));
        _error = null;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() => _error = '추천 실패: ${_brief(e)}');
    }
  }

  Future<void> _search(String q) async {
    if (q.trim().isEmpty && _yearFilter == null) return;
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      // year 필터가 있으면 q가 비어도 검색 가능 (모든 곡 중 그 연도)
      final searchQ = q.trim().isEmpty ? 'a' : q;
      final results = await Future.wait([
        _api.search(q: searchQ, year: _yearFilter, limit: 50),
        _api.suggest(q.trim().isEmpty ? '${_yearFilter ?? ''}' : q, k: 5),
        _api.searchUsers(q, limit: 10).catchError((_) => <Map<String, dynamic>>[]),
        _api.myFollowings().catchError((_) => <Map<String, dynamic>>[]),
      ]);
      if (!mounted) return;
      final followings = (results[3] as List).cast<Map<String, dynamic>>();
      setState(() {
        _result = results[0] as SearchResult;
        _suggest = results[1] as SuggestResult;
        _userResults = (results[2] as List).cast<Map<String, dynamic>>();
        _followedIds
          ..clear()
          ..addAll(followings.map((u) => (u['id'] ?? 0) as int));
        _autoNodes = [];
      });
    } catch (e) {
      if (!mounted) return;
      setState(() => _error = '검색 실패: ${_brief(e)}');
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  String _brief(Object e) {
    final s = e.toString();
    return s.length > 80 ? '${s.substring(0, 80)}…' : s;
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final hasResults = _result != null && (_result!.songs.isNotEmpty || _userResults.isNotEmpty);
    final autoVisible = _autoNodes.isNotEmpty && _result == null;

    return Scaffold(
      appBar: AppBar(
        leading: BackButton(onPressed: () => context.go(RoutePaths.home)),
        title: TextField(
          controller: _ctrl,
          autofocus: true,
          onChanged: _onChanged,
          textInputAction: TextInputAction.search,
          onSubmitted: _search,
          decoration: const InputDecoration(
            hintText: '노래·아티스트·감정 검색',
            border: InputBorder.none,
          ),
        ),
        actions: [
          if (_ctrl.text.isNotEmpty)
            IconButton(
              icon: const Icon(Icons.clear),
              onPressed: () {
                _ctrl.clear();
                setState(() {
                  _autoNodes = [];
                  _suggest = null;
                  _result = null;
                });
              },
            ),
          IconButton(
            icon: const Icon(Icons.search),
            onPressed: () => _search(_ctrl.text),
          ),
        ],
      ),
      body: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          if (_error != null)
            _ErrorBanner(message: _error!),

          // 오타 교정 카드 — 결과 없거나 corrected 있을 때
          if (_suggest != null && _suggest!.corrected != null && _suggest!.corrected != _ctrl.text)
            _CorrectionCard(
              query: _ctrl.text,
              corrected: _suggest!.corrected!,
              onTap: () {
                _ctrl.text = _suggest!.corrected!;
                _search(_suggest!.corrected!);
              },
            ),

          // 연관 검색어 칩 — 검색 결과가 있을 때
          if (hasResults && _suggest != null && _suggest!.related.isNotEmpty)
            _RelatedChips(
              terms: _suggest!.related,
              onTap: (t) {
                _ctrl.text = t;
                _search(t);
              },
            ),

          if (_loading)
            const Padding(
              padding: EdgeInsets.all(32),
              child: Center(child: CircularProgressIndicator()),
            )
          else if (autoVisible || _userResults.isNotEmpty)
            Expanded(
              child: ListView(
                children: [
                  if (_userResults.isNotEmpty) ...[
                    const Padding(
                      padding: EdgeInsets.fromLTRB(16, 8, 16, 4),
                      child: Row(children: [
                        Icon(Icons.person, color: AppColors.brandPink, size: 18),
                        SizedBox(width: 6),
                        Text('사용자', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 13)),
                      ]),
                    ),
                    SizedBox(
                      height: 64,
                      child: ListView.separated(
                        scrollDirection: Axis.horizontal,
                        padding: const EdgeInsets.symmetric(horizontal: 16),
                        itemCount: _userResults.length,
                        separatorBuilder: (_, __) => const SizedBox(width: 8),
                        itemBuilder: (_, i) {
                          final u = _userResults[i];
                          final uid = (u['id'] ?? 0) as int;
                          final av = (u['avatar_url'] ?? '').toString();
                          final isFollowing = _followedIds.contains(uid);
                          return InkWell(
                            onTap: () => context.go(RoutePaths.userProfileOf(uid)),
                            borderRadius: BorderRadius.circular(28),
                            child: Container(
                            decoration: BoxDecoration(
                              border: Border.all(color: Colors.grey.withOpacity(0.3)),
                              borderRadius: BorderRadius.circular(28),
                            ),
                            padding: const EdgeInsets.fromLTRB(6, 4, 10, 4),
                            child: Row(
                              children: [
                                CircleAvatar(
                                  radius: 18,
                                  backgroundColor: AppColors.brandPink.withOpacity(0.2),
                                  backgroundImage: av.isNotEmpty ? NetworkImage(av) : null,
                                  child: av.isEmpty ? const Icon(Icons.person, size: 18, color: AppColors.brandPink) : null,
                                ),
                                const SizedBox(width: 8),
                                Text(u['nickname']?.toString() ?? '',
                                    style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 13)),
                                const SizedBox(width: 8),
                                InkWell(
                                  onTap: () async {
                                    try {
                                      if (isFollowing) {
                                        await _api.unfollowUser(uid);
                                        setState(() => _followedIds.remove(uid));
                                      } else {
                                        await _api.followUser(uid);
                                        setState(() => _followedIds.add(uid));
                                      }
                                    } catch (e) {
                                      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(
                                        backgroundColor: AppColors.brandPink,
                                        content: Text(e.toString().contains('401') ? '로그인 필요' : '실패'),
                                      ));
                                    }
                                  },
                                  child: Container(
                                    padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                                    decoration: BoxDecoration(
                                      color: isFollowing ? Colors.grey.withOpacity(0.2) : AppColors.brandPink,
                                      borderRadius: BorderRadius.circular(12),
                                    ),
                                    child: Text(
                                      isFollowing ? '팔로잉' : '팔로우',
                                      style: TextStyle(
                                        fontSize: 11, fontWeight: FontWeight.w700,
                                        color: isFollowing ? Colors.black87 : Colors.white,
                                      ),
                                    ),
                                  ),
                                ),
                              ],
                            ),
                          ));
                        },
                      ),
                    ),
                    const Divider(height: 16),
                  ],
                  if (_autoNodes.isNotEmpty) ...[
                    const Padding(
                      padding: EdgeInsets.fromLTRB(16, 4, 16, 4),
                      child: Row(children: [
                        Icon(Icons.music_note, color: AppColors.brandPink, size: 18),
                        SizedBox(width: 6),
                        Text('곡·아티스트', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 13)),
                      ]),
                    ),
                    ..._autoNodes.map((n) => ListTile(
                      leading: Icon(_iconForType(n.type)),
                      title: Text(n.label),
                      subtitle: Text(n.type, style: const TextStyle(fontSize: 11, color: Colors.black54)),
                      trailing: const Icon(Icons.north_west, size: 16),
                      onTap: () { _ctrl.text = n.label; _search(n.label); },
                    )),
                  ],
                ],
              ),
            )
          else if (hasResults)
            Expanded(child: _ResultList(
              result: _result!,
              users: _userResults,
              followedIds: _followedIds,
              onToggleFollow: (uid, isFollowing) async {
                try {
                  if (isFollowing) {
                    await _api.unfollowUser(uid);
                    setState(() => _followedIds.remove(uid));
                  } else {
                    await _api.followUser(uid);
                    setState(() => _followedIds.add(uid));
                  }
                } catch (e) {
                  if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(
                    backgroundColor: AppColors.brandPink,
                    content: Text(e.toString().contains('401') ? '로그인 필요' : '실패: $e'),
                  ));
                }
              },
            ))
          else if (_ctrl.text.isNotEmpty && !_loading && _suggest != null && _suggest!.corrected == null && _suggest!.candidates.isEmpty)
            Padding(
              padding: const EdgeInsets.all(32),
              child: Center(
                child: Text('일치하는 노래가 없습니다',
                    style: TextStyle(color: theme.colorScheme.onSurface.withOpacity(0.5))),
              ),
            )
          else if (_ctrl.text.isEmpty)
            Expanded(child: _PopularSection(
              popular: _popular,
              onTap: (t) {
                _ctrl.text = t;
                _search(t);
              },
            )),
        ],
      ),
    );
  }
}

class _ErrorBanner extends StatelessWidget {
  const _ErrorBanner({required this.message});
  final String message;
  @override
  Widget build(BuildContext context) => Container(
        margin: const EdgeInsets.all(12),
        padding: const EdgeInsets.all(12),
        decoration: BoxDecoration(
          color: AppColors.brandPink.withOpacity(0.08),
          borderRadius: BorderRadius.circular(8),
          border: Border.all(color: AppColors.brandPink.withOpacity(0.3)),
        ),
        child: Text(message, style: TextStyle(color: AppColors.brandPink)),
      );
}

class _CorrectionCard extends StatelessWidget {
  const _CorrectionCard({required this.query, required this.corrected, required this.onTap});
  final String query;
  final String corrected;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: onTap,
      child: Container(
        margin: const EdgeInsets.fromLTRB(12, 8, 12, 4),
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
        decoration: BoxDecoration(
          gradient: AppColors.softBackgroundGradient(),
          borderRadius: BorderRadius.circular(12),
          border: Border.all(color: AppColors.brandOrange.withOpacity(0.4)),
        ),
        child: Row(
          children: [
            const Icon(Icons.auto_fix_high, color: AppColors.brandOrange, size: 20),
            const SizedBox(width: 10),
            Expanded(
              child: RichText(
                text: TextSpan(
                  style: TextStyle(color: Colors.black87, fontSize: AppTypography.bodyMedium),
                  children: [
                    const TextSpan(text: '혹시 '),
                    TextSpan(text: '"$corrected"', style: const TextStyle(fontWeight: FontWeight.bold, color: AppColors.brandPink)),
                    const TextSpan(text: '를 찾으셨나요?'),
                  ],
                ),
              ),
            ),
            const Icon(Icons.chevron_right, color: AppColors.brandOrange),
          ],
        ),
      ),
    );
  }
}

class _RelatedChips extends StatelessWidget {
  const _RelatedChips({required this.terms, required this.onTap});
  final List<String> terms;
  final void Function(String) onTap;

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      height: 44,
      child: ListView.separated(
        scrollDirection: Axis.horizontal,
        padding: const EdgeInsets.fromLTRB(12, 6, 12, 6),
        itemCount: terms.length + 1,
        separatorBuilder: (_, __) => const SizedBox(width: 8),
        itemBuilder: (context, i) {
          if (i == 0) {
            return Center(
              child: Text('연관: ', style: TextStyle(color: Colors.black54, fontSize: AppTypography.bodySmall)),
            );
          }
          final t = terms[i - 1];
          return ActionChip(
            label: Text(t),
            backgroundColor: AppColors.brandYellow.withOpacity(0.18),
            side: BorderSide(color: AppColors.brandOrange.withOpacity(0.3)),
            onPressed: () => onTap(t),
          );
        },
      ),
    );
  }
}

class _AutocompleteList extends StatelessWidget {
  const _AutocompleteList({required this.nodes, required this.onTap});
  final List<GraphNode> nodes;
  final void Function(String) onTap;

  @override
  Widget build(BuildContext context) {
    return ListView.builder(
      itemCount: nodes.length,
      itemBuilder: (context, i) {
        final n = nodes[i];
        return ListTile(
          leading: Icon(_iconForType(n.type)),
          title: Text(n.label),
          subtitle: Text(n.type, style: const TextStyle(fontSize: 11, color: Colors.black54)),
          trailing: const Icon(Icons.north_west, size: 16),
          onTap: () => onTap(n.label),
        );
      },
    );
  }
}

class _ResultList extends StatelessWidget {
  const _ResultList({
    required this.result,
    required this.users,
    required this.followedIds,
    required this.onToggleFollow,
  });
  final SearchResult result;
  final List<Map<String, dynamic>> users;
  final Set<int> followedIds;
  final void Function(int userId, bool isFollowing) onToggleFollow;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        // 사용자 결과 (있으면 상단에 카드 row)
        if (users.isNotEmpty) ...[
          const Padding(
            padding: EdgeInsets.fromLTRB(16, 8, 16, 4),
            child: Row(children: [
              Icon(Icons.person, color: AppColors.brandPink, size: 18),
              SizedBox(width: 6),
              Text('사용자', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 13)),
            ]),
          ),
          SizedBox(
            height: 64,
            child: ListView.separated(
              scrollDirection: Axis.horizontal,
              padding: const EdgeInsets.symmetric(horizontal: 16),
              itemCount: users.length,
              separatorBuilder: (_, __) => const SizedBox(width: 8),
              itemBuilder: (_, i) {
                final u = users[i];
                final uid = (u['id'] ?? 0) as int;
                final av = (u['avatar_url'] ?? '').toString();
                final isFollowing = followedIds.contains(uid);
                return Container(
                  decoration: BoxDecoration(
                    border: Border.all(color: Colors.grey.withOpacity(0.3)),
                    borderRadius: BorderRadius.circular(28),
                  ),
                  padding: const EdgeInsets.fromLTRB(6, 4, 10, 4),
                  child: Row(
                    children: [
                      CircleAvatar(
                        radius: 18,
                        backgroundColor: AppColors.brandPink.withOpacity(0.2),
                        backgroundImage: av.isNotEmpty ? NetworkImage(av) : null,
                        child: av.isEmpty ? const Icon(Icons.person, size: 18, color: AppColors.brandPink) : null,
                      ),
                      const SizedBox(width: 8),
                      Text(u['nickname']?.toString() ?? '',
                          style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 13)),
                      const SizedBox(width: 8),
                      InkWell(
                        onTap: () => onToggleFollow(uid, isFollowing),
                        child: Container(
                          padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                          decoration: BoxDecoration(
                            color: isFollowing ? Colors.grey.withOpacity(0.2) : AppColors.brandPink,
                            borderRadius: BorderRadius.circular(12),
                          ),
                          child: Text(
                            isFollowing ? '팔로잉' : '팔로우',
                            style: TextStyle(
                              fontSize: 11, fontWeight: FontWeight.w700,
                              color: isFollowing ? Colors.black87 : Colors.white,
                            ),
                          ),
                        ),
                      ),
                    ],
                  ),
                );
              },
            ),
          ),
          const Divider(height: 16),
        ],
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 8, 16, 4),
          child: Text(
            '곡 ${result.total}건 (${result.queryTimeMs.toStringAsFixed(0)}ms)',
            style: const TextStyle(color: Colors.black54, fontSize: 12),
          ),
        ),
        Expanded(
          child: ListView.separated(
            itemCount: result.songs.length,
            separatorBuilder: (_, __) => const Divider(height: 1),
            itemBuilder: (context, i) {
              final s = result.songs[i];
              return ListTile(
                leading: ClipRRect(
                  borderRadius: BorderRadius.circular(8),
                  child: SizedBox(
                    width: 44, height: 44,
                    child: s.coverUrl != null
                        ? Image.network(
                            _absUrl(s.coverUrl!),
                            fit: BoxFit.cover,
                            errorBuilder: (_, __, ___) => Container(
                              color: _moodColor(s.mood).withOpacity(0.18),
                              child: Icon(Icons.music_note, color: _moodColor(s.mood)),
                            ),
                          )
                        : Container(
                            color: _moodColor(s.mood).withOpacity(0.18),
                            child: Icon(Icons.music_note, color: _moodColor(s.mood)),
                          ),
                  ),
                ),
                title: Text(s.title, maxLines: 1, overflow: TextOverflow.ellipsis),
                subtitle: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      [s.artist, if (s.year != null) '${s.year}'].whereType<String>().join(' · '),
                      style: const TextStyle(color: Colors.black54),
                    ),
                    if (s.matchedLyric != null) Padding(
                      padding: const EdgeInsets.only(top: 2),
                      child: Container(
                        padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
                        decoration: BoxDecoration(
                          color: AppColors.brandYellow.withOpacity(0.25),
                          borderRadius: BorderRadius.circular(4),
                        ),
                        child: Text('🎤 ${s.matchedLyric}',
                            style: const TextStyle(fontSize: 11, color: Colors.black87),
                            maxLines: 1, overflow: TextOverflow.ellipsis),
                      ),
                    ),
                  ],
                ),
                trailing: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    if (s.mood != null)
                      Container(
                        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                        decoration: BoxDecoration(
                          color: _moodColor(s.mood).withOpacity(0.12),
                          borderRadius: BorderRadius.circular(8),
                        ),
                        child: Text(s.mood!, style: TextStyle(fontSize: 11, color: _moodColor(s.mood))),
                      ),
                    if (s.sentenceCount > 0)
                      Padding(
                        padding: const EdgeInsets.only(top: 2),
                        child: Text('${s.sentenceCount} 문장', style: const TextStyle(fontSize: 10, color: Colors.black45)),
                      ),
                  ],
                ),
                onTap: () => context.go(RoutePaths.songDetailOf(s.songId)),
              );
            },
          ),
        ),
      ],
    );
  }
}

class _PopularSection extends StatelessWidget {
  const _PopularSection({required this.popular, required this.onTap});
  final Map<String, List<String>>? popular;
  final void Function(String) onTap;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    if (popular == null) {
      return const Center(child: CircularProgressIndicator());
    }
    final moods = popular!['moods'] ?? [];
    final artists = popular!['artists'] ?? [];

    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 16, 16, 32),
      children: [
        // ── 지금 기분은? ──
        Text('지금 기분은?',
            style: TextStyle(fontSize: AppTypography.titleMedium, fontWeight: AppTypography.bold, color: theme.colorScheme.onSurface)),
        const SizedBox(height: 8),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: ['기쁨', '슬픔', '분노', '불안', '상처', '당황'].map((m) => ActionChip(
            label: Text(m),
            backgroundColor: AppColors.brandPink.withOpacity(0.10),
            side: BorderSide(color: AppColors.brandPink.withOpacity(0.4)),
            onPressed: () => onTap(m),
          )).toList(),
        ),
        const SizedBox(height: 20),

        Row(children: [
          Icon(Icons.local_fire_department, color: AppColors.brandPink, size: 20),
          const SizedBox(width: 6),
          Text('인기 검색어',
              style: TextStyle(
                fontSize: AppTypography.titleMedium,
                fontWeight: AppTypography.bold,
                color: theme.colorScheme.onSurface,
              )),
        ]),
        const SizedBox(height: 12),
        Text('감정', style: TextStyle(color: theme.colorScheme.onSurface.withOpacity(0.6), fontSize: 12)),
        const SizedBox(height: 6),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: moods.map((m) => ActionChip(
            label: Text(m),
            avatar: Icon(Icons.mood, size: 16, color: _moodColor(m)),
            backgroundColor: _moodColor(m).withOpacity(0.10),
            side: BorderSide(color: _moodColor(m).withOpacity(0.4)),
            onPressed: () => onTap(m),
          )).toList(),
        ),
        const SizedBox(height: 18),
        Text('인기 아티스트', style: TextStyle(color: theme.colorScheme.onSurface.withOpacity(0.6), fontSize: 12)),
        const SizedBox(height: 6),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: artists.asMap().entries.map((e) {
            final idx = e.key + 1;
            return ActionChip(
              label: Text('$idx  ${e.value}'),
              backgroundColor: AppColors.brandYellow.withOpacity(0.18),
              side: BorderSide(color: AppColors.brandOrange.withOpacity(0.3)),
              onPressed: () => onTap(e.value),
            );
          }).toList(),
        ),
        const SizedBox(height: 24),
        Center(
          child: Text(
            '곡명·아티스트·감정으로 KG를 탐색하세요',
            style: TextStyle(color: theme.colorScheme.onSurface.withOpacity(0.4), fontSize: 12),
          ),
        ),
      ],
    );
  }
}

IconData _iconForType(String type) {
  switch (type) {
    case 'Song':
      return Icons.music_note_outlined;
    case 'Artist':
      return Icons.person_outlined;
    case 'Album':
      return Icons.album_outlined;
    case 'Genre':
      return Icons.category_outlined;
    case 'Mood':
      return Icons.mood_outlined;
    default:
      return Icons.circle_outlined;
  }
}


String _absUrl(String url) =>
    url.startsWith('http') ? url : (kIsWeb ? '${Uri.base.origin}$url' : 'http://localhost:8080$url');

Color _moodColor(String? mood) {
  switch (mood) {
    case '기쁨':
      return AppColors.brandYellow;
    case '슬픔':
      return Colors.blueAccent;
    case '분노':
      return AppColors.brandPink;
    case '불안':
      return Colors.deepPurple;
    case '상처':
      return Colors.brown;
    case '당황':
      return AppColors.brandOrange;
    default:
      return Colors.grey;
  }
}
