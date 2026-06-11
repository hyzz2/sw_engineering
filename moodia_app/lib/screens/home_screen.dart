import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:google_fonts/google_fonts.dart';

import '../api/api_client.dart';
import '../api/models.dart';
import '../routes/route_paths.dart';
import '../theme/app_colors.dart';
import '../theme/app_typography.dart';

/// 홈 — 5섹션 KG 추천. 무드/주제 칩은 검색 페이지로 이동.
class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  late final ApiClient _api;
  Map<String, dynamic>? _sections;
  List<Map<String, dynamic>> _stories = [];
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _api = ApiClient(baseUrl: kIsWeb ? '${Uri.base.origin}/v1' : 'http://localhost:8080/v1');
    _load();
  }

  Future<void> _load() async {
    try {
      final results = await Future.wait([
        _api.homeSections(perSection: 6),
        _api.storiesFeed(hours: 24).catchError((_) => <Map<String, dynamic>>[]),
      ]);
      if (!mounted) return;
      setState(() {
        _sections = results[0] as Map<String, dynamic>;
        _stories = (results[1] as List).cast<Map<String, dynamic>>();
        _loading = false;
      });
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  static List<SongSummary> _toSongs(dynamic raw) {
    if (raw is! List) return [];
    return raw.map((j) => SongSummary.fromJson(Map<String, dynamic>.from(j))).toList();
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final s = _sections;

    return Scaffold(
      appBar: AppBar(
        title: ShaderMask(
          shaderCallback: (b) => AppColors.brandGradient.createShader(b),
          child: Text(
            'MOODIA',
            style: GoogleFonts.rajdhani(
              fontSize: 28,
              fontWeight: FontWeight.w400,
              color: AppColors.white,
              letterSpacing: 1.5,
            ),
          ),
        ),
        actions: [
          IconButton(
            icon: const Icon(Icons.person_outline),
            onPressed: () => context.go(RoutePaths.mypage),
          ),
        ],
      ),
      body: Stack(
        children: [
          Positioned.fill(
            child: Opacity(
              opacity: 0.07,
              child: Image.asset('assets/images/main-logo.png', fit: BoxFit.contain),
            ),
          ),
          ListView(
            padding: const EdgeInsets.fromLTRB(16, 16, 16, 32),
            children: [
              GestureDetector(
                onTap: () => context.go(RoutePaths.search),
                child: const _GradientSearchBar(),
              ),
              const SizedBox(height: 16),
              _StoryRow(stories: _stories),
              const SizedBox(height: 16),
              if (_loading)
                const Padding(
                  padding: EdgeInsets.all(40),
                  child: Center(child: CircularProgressIndicator()),
                )
              else if (s != null) ...[
                _Section(title: '오늘의 추천', songs: _toSongs(s['today'])),
                const SizedBox(height: 24),
                _Section(title: '지금 많이 찾는 노래', songs: _toSongs(s['popular'])),
                const SizedBox(height: 24),
                _GenreSection(byGenre: Map<String, dynamic>.from(s['by_genre'] ?? {})),
                const SizedBox(height: 24),
                _EraSection(byEra: Map<String, dynamic>.from(s['by_era'] ?? {})),
                const SizedBox(height: 24),
                _ArtistSection(artists: List<Map<String, dynamic>>.from(s['artists'] ?? [])),
              ],
            ],
          ),
        ],
      ),
      bottomNavigationBar: _buildBottomNav(context, theme, 0),
    );
  }
}

BottomNavigationBar _buildBottomNav(BuildContext context, ThemeData theme, int idx) {
  return BottomNavigationBar(
    currentIndex: idx,
    onTap: (i) {
      switch (i) {
        case 0:
          context.go(RoutePaths.home);
        case 1:
          context.go(RoutePaths.search);
        case 2:
          context.go(RoutePaths.playlist);
        case 3:
          context.go(RoutePaths.mypage);
      }
    },
    items: const [
      BottomNavigationBarItem(icon: Icon(Icons.home_outlined), label: '홈'),
      BottomNavigationBarItem(icon: Icon(Icons.search), label: '검색'),
      BottomNavigationBarItem(icon: Icon(Icons.queue_music_outlined), label: '플레이리스트'),
      BottomNavigationBarItem(icon: Icon(Icons.person_outline), label: '마이페이지'),
    ],
  );
}

// ── 단순 섹션 (가로 스크롤 카드) ─────────────────────────────────────
class _Section extends StatelessWidget {
  const _Section({required this.title, required this.songs});
  final String title;
  final List<SongSummary> songs;
  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _SectionTitle(title: title, count: '${songs.length}곡'),
        const SizedBox(height: 12),
        SizedBox(
          height: 200,
          child: songs.isEmpty
              ? const Center(child: Text('데이터 없음', style: TextStyle(color: Colors.grey)))
              : ListView.separated(
                  scrollDirection: Axis.horizontal,
                  itemCount: songs.length,
                  separatorBuilder: (_, __) => const SizedBox(width: 12),
                  itemBuilder: (_, i) => _SongCard(song: songs[i], colorIndex: i),
                ),
        ),
      ],
    );
  }
}

// ── 장르별 섹션 (장르 라벨 + 곡 가로 스크롤, 한 row 안에 모든 장르 묶음) ──
class _GenreSection extends StatelessWidget {
  const _GenreSection({required this.byGenre});
  final Map<String, dynamic> byGenre;
  @override
  Widget build(BuildContext context) {
    if (byGenre.isEmpty) return const SizedBox.shrink();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _SectionTitle(title: '장르별 인기', count: '${byGenre.length}장르'),
        const SizedBox(height: 12),
        ...byGenre.entries.map((e) {
          final songs = _HomeScreenState._toSongs(e.value);
          return Padding(
            padding: const EdgeInsets.only(bottom: 16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                  decoration: BoxDecoration(
                    color: AppColors.brandPink.withOpacity(0.15),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Text(e.key, style: const TextStyle(color: AppColors.brandPink, fontWeight: FontWeight.w700, fontSize: 12)),
                ),
                const SizedBox(height: 8),
                SizedBox(
                  height: 200,
                  child: ListView.separated(
                    scrollDirection: Axis.horizontal,
                    itemCount: songs.length,
                    separatorBuilder: (_, __) => const SizedBox(width: 12),
                    itemBuilder: (_, i) => _SongCard(song: songs[i], colorIndex: i),
                  ),
                ),
              ],
            ),
          );
        }),
      ],
    );
  }
}

// ── 시대별 인기 (사진처럼 4년도 카드 한 row, 카드 안에 곡 그리드) ─────
class _EraSection extends StatelessWidget {
  const _EraSection({required this.byEra});
  final Map<String, dynamic> byEra;
  @override
  Widget build(BuildContext context) {
    if (byEra.isEmpty) return const SizedBox.shrink();
    final years = byEra.keys.toList()..sort();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const _SectionTitle(title: '시대별 인기', count: ''),
        const SizedBox(height: 12),
        SizedBox(
          height: 230,
          child: ListView.separated(
            scrollDirection: Axis.horizontal,
            itemCount: years.length,
            separatorBuilder: (_, __) => const SizedBox(width: 12),
            itemBuilder: (_, i) {
              final y = years[i];
              final songs = _HomeScreenState._toSongs(byEra[y]).take(4).toList();
              return InkWell(
                onTap: () => context.go('${RoutePaths.search}?year=$y'),
                child: _EraCard(year: y, songs: songs),
              );
            },
          ),
        ),
      ],
    );
  }
}

class _EraCard extends StatelessWidget {
  const _EraCard({required this.year, required this.songs});
  final String year;
  final List<SongSummary> songs;

  static String _absUrl(String url) =>
      url.startsWith('http') ? url : (kIsWeb ? '${Uri.base.origin}$url' : 'http://localhost:8080$url');

  @override
  Widget build(BuildContext context) {
    return Container(
      width: 200,
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: Colors.grey.withOpacity(0.08),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: Colors.grey.withOpacity(0.3)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('${year}년', style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14)),
          const SizedBox(height: 8),
          Expanded(
            child: GridView.builder(
              physics: const NeverScrollableScrollPhysics(),
              gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                crossAxisCount: 2,
                mainAxisSpacing: 6,
                crossAxisSpacing: 6,
              ),
              itemCount: songs.length.clamp(0, 4),
              itemBuilder: (_, i) {
                final s = songs[i];
                return InkWell(
                  onTap: () => context.go(RoutePaths.songDetailOf(s.songId)),
                  child: ClipRRect(
                    borderRadius: BorderRadius.circular(8),
                    child: s.coverUrl != null
                        ? Image.network(_absUrl(s.coverUrl!), fit: BoxFit.cover,
                            errorBuilder: (_, __, ___) => _ph(i))
                        : _ph(i),
                  ),
                );
              },
            ),
          ),
        ],
      ),
    );
  }

  Widget _ph(int i) {
    const cs = [AppColors.brandPink, AppColors.brandOrange, AppColors.brandYellow];
    return Container(
      color: cs[i % cs.length].withOpacity(0.6),
      child: const Icon(Icons.music_note, color: Colors.white),
    );
  }
}

// ── 아티스트 섹션 (원형 대표 앨범 이미지) ─────────
class _ArtistSection extends StatelessWidget {
  const _ArtistSection({required this.artists});
  final List<Map<String, dynamic>> artists;
  @override
  Widget build(BuildContext context) {
    if (artists.isEmpty) return const SizedBox.shrink();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _SectionTitle(title: '아티스트', count: '${artists.length}명'),
        const SizedBox(height: 12),
        SizedBox(
          height: 124,
          child: ListView.separated(
            scrollDirection: Axis.horizontal,
            itemCount: artists.length,
            separatorBuilder: (_, __) => const SizedBox(width: 16),
            itemBuilder: (_, i) {
              final a = artists[i];
              final songs = _HomeScreenState._toSongs(a['songs']);
              final name = (a['artist'] ?? '').toString();
              final repCover = songs.firstWhere(
                (s) => s.coverUrl != null,
                orElse: () => SongSummary(songId: '', title: ''),
              ).coverUrl;
              return _ArtistCircle(name: name, coverUrl: repCover);
            },
          ),
        ),
      ],
    );
  }
}

class _ArtistCircle extends StatelessWidget {
  const _ArtistCircle({required this.name, required this.coverUrl});
  final String name;
  final String? coverUrl;
  static String _absUrl(String url) =>
      url.startsWith('http') ? url : (kIsWeb ? '${Uri.base.origin}$url' : 'http://localhost:8080$url');

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: () => context.go('${RoutePaths.search}?q=${Uri.encodeComponent(name)}'),
      borderRadius: BorderRadius.circular(48),
      child: SizedBox(
        width: 96,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              width: 80, height: 80,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                gradient: const LinearGradient(
                  colors: [AppColors.brandPink, AppColors.brandOrange, AppColors.brandYellow],
                ),
              ),
              padding: const EdgeInsets.all(2),
              child: ClipOval(
                child: Container(
                  color: Theme.of(context).scaffoldBackgroundColor,
                  padding: const EdgeInsets.all(2),
                  child: ClipOval(
                    child: coverUrl != null
                        ? Image.network(_absUrl(coverUrl!), fit: BoxFit.cover,
                            errorBuilder: (_, __, ___) => _ph())
                        : _ph(),
                  ),
                ),
              ),
            ),
            const SizedBox(height: 6),
            Text(
              name,
              maxLines: 2,
              textAlign: TextAlign.center,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(fontSize: 11, fontWeight: FontWeight.w600, height: 1.2),
            ),
          ],
        ),
      ),
    );
  }

  Widget _ph() => Container(
        color: AppColors.brandPink.withOpacity(0.15),
        child: const Icon(Icons.person, color: AppColors.brandPink, size: 32),
      );
}

class _SectionTitle extends StatelessWidget {
  const _SectionTitle({required this.title, required this.count});
  final String title;
  final String count;
  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Text(title,
            style: TextStyle(fontSize: AppTypography.titleMedium, fontWeight: AppTypography.bold,
                color: Theme.of(context).colorScheme.onSurface)),
        const Spacer(),
        if (count.isNotEmpty) Text(count, style: TextStyle(color: AppColors.grey600, fontSize: AppTypography.bodySmall)),
      ],
    );
  }
}

class _SongCard extends StatelessWidget {
  const _SongCard({required this.song, required this.colorIndex});
  final SongSummary song;
  final int colorIndex;

  static String _absUrl(String url) =>
      url.startsWith('http') ? url : (kIsWeb ? '${Uri.base.origin}$url' : 'http://localhost:8080$url');

  @override
  Widget build(BuildContext context) {
    final colors = [AppColors.brandPink, AppColors.brandOrange, AppColors.brandYellow];
    final tint = colors[colorIndex % colors.length];
    const cardW = 130.0;
    const imgH = 130.0;
    const textBlockH = 56.0;

    return GestureDetector(
      onTap: () => context.go(RoutePaths.songDetailOf(song.songId)),
      child: Card(
        clipBehavior: Clip.antiAlias,
        child: SizedBox(
          width: cardW, height: imgH + textBlockH,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              SizedBox(
                width: cardW, height: imgH,
                child: song.coverUrl != null
                    ? Image.network(_absUrl(song.coverUrl!), fit: BoxFit.cover,
                        errorBuilder: (_, __, ___) => _Placeholder(tint: tint))
                    : _Placeholder(tint: tint),
              ),
              SizedBox(
                height: textBlockH,
                child: Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 6),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Text(song.title, style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w600), maxLines: 1, overflow: TextOverflow.ellipsis),
                      const SizedBox(height: 2),
                      Text(song.artist ?? '',
                          style: TextStyle(fontSize: 11, color: Theme.of(context).colorScheme.onSurface.withOpacity(0.6)),
                          maxLines: 1, overflow: TextOverflow.ellipsis),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

/// 인스타 스토리 row — 사용자별 그룹화. 한 원 클릭 시 그 사용자의 24h 스토리 시퀀스 viewer.
class _StoryRow extends StatelessWidget {
  const _StoryRow({required this.stories});
  final List<Map<String, dynamic>> stories;
  static String _absUrl(String url) =>
      url.startsWith('http') ? url : (kIsWeb ? '${Uri.base.origin}$url' : 'http://localhost:8080$url');

  @override
  Widget build(BuildContext context) {
    if (stories.isEmpty) {
      return Padding(
        padding: const EdgeInsets.symmetric(vertical: 4),
        child: Row(
          children: [
            const Icon(Icons.auto_stories, color: AppColors.brandPink, size: 18),
            const SizedBox(width: 6),
            Text('팔로우한 사용자의 스토리가 여기에 표시됩니다',
                style: TextStyle(color: Colors.black.withOpacity(0.4), fontSize: 12)),
          ],
        ),
      );
    }
    // 사용자별 그룹화 (created_at DESC 순서 유지)
    final byUser = <int, List<Map<String, dynamic>>>{};
    final order = <int>[];
    for (final s in stories) {
      final uid = (s['user_id'] ?? 0) as int;
      if (!byUser.containsKey(uid)) {
        byUser[uid] = [];
        order.add(uid);
      }
      byUser[uid]!.add(s);
    }
    return SizedBox(
      height: 110,
      child: ListView.separated(
        scrollDirection: Axis.horizontal,
        itemCount: order.length,
        separatorBuilder: (_, __) => const SizedBox(width: 12),
        itemBuilder: (_, i) {
          final uid = order[i];
          final group = byUser[uid]!;
          final first = group.first;
          final nick = (first['nickname'] ?? '?').toString();
          final cover = (first['cover_url'] as String?) ??
              (group.firstWhere((s) => s['cover_url'] != null,
                  orElse: () => {})['cover_url'] as String?);
          return InkWell(
            onTap: () => _showStoryGroup(context, nick, group),
            child: SizedBox(
              width: 76,
              child: Column(
                children: [
                  Stack(clipBehavior: Clip.none, children: [
                    Container(
                      width: 70, height: 70,
                      padding: const EdgeInsets.all(2),
                      decoration: const BoxDecoration(
                        shape: BoxShape.circle,
                        gradient: LinearGradient(
                          colors: [AppColors.brandPink, AppColors.brandOrange, AppColors.brandYellow],
                        ),
                      ),
                      child: ClipOval(
                        child: Container(
                          color: Theme.of(context).scaffoldBackgroundColor,
                          padding: const EdgeInsets.all(2),
                          child: ClipOval(
                            child: cover != null
                                ? Image.network(_absUrl(cover), fit: BoxFit.cover,
                                    errorBuilder: (_, __, ___) => _ph())
                                : _ph(),
                          ),
                        ),
                      ),
                    ),
                    if (group.length > 1)
                      Positioned(
                        right: -4, top: -4,
                        child: Container(
                          padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
                          decoration: BoxDecoration(
                            color: AppColors.brandPink,
                            borderRadius: BorderRadius.circular(10),
                            border: Border.all(color: Colors.white, width: 1.5),
                          ),
                          child: Text('${group.length}',
                              style: const TextStyle(color: Colors.white, fontSize: 10, fontWeight: FontWeight.w700)),
                        ),
                      ),
                  ]),
                  const SizedBox(height: 4),
                  Text(nick, maxLines: 1, overflow: TextOverflow.ellipsis,
                      style: const TextStyle(fontSize: 10, fontWeight: FontWeight.w600)),
                ],
              ),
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

  void _showStoryGroup(BuildContext context, String nick, List<Map<String, dynamic>> group) {
    showDialog(
      context: context,
      builder: (ctx) => _StoryViewer(nickname: nick, stories: group),
    );
  }

  void _showStory(BuildContext context, Map<String, dynamic> s) {
    showDialog(
      context: context,
      builder: (ctx) {
        final cover = s['cover_url'] as String?;
        return AlertDialog(
          contentPadding: EdgeInsets.zero,
          content: SizedBox(
            width: 320,
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                if (cover != null)
                  ClipRRect(
                    borderRadius: const BorderRadius.vertical(top: Radius.circular(12)),
                    child: Image.network(_absUrl(cover), height: 320, fit: BoxFit.cover,
                        errorBuilder: (_, __, ___) => Container(
                            height: 320, color: AppColors.brandPink.withOpacity(0.15),
                            child: const Icon(Icons.music_note, size: 80, color: AppColors.brandPink))),
                  ),
                Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(s['nickname']?.toString() ?? '',
                          style: const TextStyle(fontWeight: FontWeight.w700, color: AppColors.brandPink)),
                      const SizedBox(height: 4),
                      Text(s['song_title']?.toString() ?? '',
                          style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
                      Text(s['song_artist']?.toString() ?? '',
                          style: const TextStyle(color: Colors.black54)),
                      if ((s['message'] ?? '').toString().isNotEmpty) ...[
                        const SizedBox(height: 12),
                        Text('"${s['message']}"', style: const TextStyle(fontStyle: FontStyle.italic)),
                      ],
                    ],
                  ),
                ),
              ],
            ),
          ),
          actions: [
            TextButton(onPressed: () => Navigator.of(ctx).pop(), child: const Text('닫기')),
            ElevatedButton.icon(
              onPressed: () {
                Navigator.of(ctx).pop();
                final sid = s['song_id']?.toString() ?? '';
                if (sid.isNotEmpty) context.go(RoutePaths.songDetailOf(sid));
              },
              icon: const Icon(Icons.music_note),
              label: const Text('곡 페이지로'),
            ),
          ],
        );
      },
    );
  }
}

/// 한 사용자의 24시간 스토리들을 시퀀스로 보여주는 viewer (인스타 스타일).
class _StoryViewer extends StatefulWidget {
  const _StoryViewer({required this.nickname, required this.stories});
  final String nickname;
  final List<Map<String, dynamic>> stories;
  @override
  State<_StoryViewer> createState() => _StoryViewerState();
}

class _StoryViewerState extends State<_StoryViewer> with SingleTickerProviderStateMixin {
  int _idx = 0;
  static const _storyDuration = Duration(seconds: 5);
  late final AnimationController _progress;
  bool _paused = false;

  @override
  void initState() {
    super.initState();
    _progress = AnimationController(vsync: this, duration: _storyDuration)
      ..addStatusListener((s) {
        if (s == AnimationStatus.completed) _next();
      });
    _progress.forward();
  }

  @override
  void dispose() {
    _progress.dispose();
    super.dispose();
  }

  void _next() {
    if (!mounted) return;
    if (_idx < widget.stories.length - 1) {
      setState(() => _idx++);
      _progress
        ..reset()
        ..forward();
    } else {
      Navigator.of(context).pop();
    }
  }

  void _prev() {
    if (!mounted) return;
    if (_idx > 0) {
      setState(() => _idx--);
      _progress
        ..reset()
        ..forward();
    } else {
      _progress
        ..reset()
        ..forward();
    }
  }

  void _togglePause(bool pause) {
    setState(() => _paused = pause);
    if (pause) {
      _progress.stop();
    } else {
      _progress.forward();
    }
  }

  static String _absUrl(String url) =>
      url.startsWith('http') ? url : (kIsWeb ? '${Uri.base.origin}$url' : 'http://localhost:8080$url');

  Widget _ph() => Container(
        color: AppColors.brandPink.withOpacity(0.15),
        child: const Icon(Icons.music_note, color: AppColors.brandPink),
      );

  @override
  Widget build(BuildContext context) {
    final s = widget.stories[_idx];
    final cover = s['cover_url'] as String?;
    return AlertDialog(
      contentPadding: EdgeInsets.zero,
      content: SizedBox(
        width: 320,
        child: Column(mainAxisSize: MainAxisSize.min, children: [
          // 진행 표시 바 — 현재 스토리는 애니메이션, 이전은 가득, 이후는 비어있음
          Padding(
            padding: const EdgeInsets.fromLTRB(8, 8, 8, 0),
            child: AnimatedBuilder(
              animation: _progress,
              builder: (_, __) => Row(
                children: List.generate(widget.stories.length, (i) {
                  final value = i < _idx ? 1.0 : (i == _idx ? _progress.value : 0.0);
                  return Expanded(
                    child: Container(
                      margin: const EdgeInsets.symmetric(horizontal: 2),
                      height: 3,
                      decoration: BoxDecoration(
                        color: Colors.grey.withOpacity(0.3),
                        borderRadius: BorderRadius.circular(2),
                      ),
                      child: FractionallySizedBox(
                        alignment: Alignment.centerLeft,
                        widthFactor: value,
                        child: Container(
                          decoration: BoxDecoration(
                            color: AppColors.brandPink,
                            borderRadius: BorderRadius.circular(2),
                          ),
                        ),
                      ),
                    ),
                  );
                }),
              ),
            ),
          ),
          // 메시지 + 해시태그 분리
          Builder(builder: (_) {
            final raw = (s['message'] ?? '').toString();
            final tags = <String>[];
            final body = <String>[];
            for (final tok in raw.split(RegExp(r'\s+'))) {
              if (tok.startsWith('#') && tok.length > 1) {
                tags.add(tok.substring(1));
              } else if (tok.isNotEmpty) {
                body.add(tok);
              }
            }
            final bodyText = body.join(' ');

            // IntrinsicHeight로 Stack을 콘텐츠 높이에 맞춰 tight하게 묶음
            // (이전에 unbounded 컨텍스트에서 Positioned.fill이 세로 무한 확장하여 다이얼로그가 거대해지는 버그)
            return IntrinsicHeight(
              child: Stack(children: [
                Padding(
                  padding: const EdgeInsets.fromLTRB(16, 12, 16, 12),
                  child: Column(mainAxisSize: MainAxisSize.min,
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      // 좌측 작은 커버 + 우측 제목/아티스트
                      Row(crossAxisAlignment: CrossAxisAlignment.center, children: [
                        ClipRRect(
                          borderRadius: BorderRadius.circular(8),
                          child: SizedBox(
                            width: 48, height: 48,
                            child: cover != null
                                ? Image.network(_absUrl(cover), fit: BoxFit.cover,
                                    errorBuilder: (_, __, ___) => _ph())
                                : _ph(),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                            Text(s['song_title']?.toString() ?? '',
                                style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w700),
                                maxLines: 1, overflow: TextOverflow.ellipsis),
                            Text(s['song_artist']?.toString() ?? '',
                                style: const TextStyle(color: Colors.black54, fontSize: 11)),
                          ]),
                        ),
                      ]),
                      const SizedBox(height: 10),
                      // 가운데 메시지 박스 (compact, no minHeight)
                      Container(
                        width: double.infinity,
                        padding: const EdgeInsets.all(10),
                        decoration: BoxDecoration(
                          border: Border.all(color: AppColors.brandPink.withOpacity(0.4), width: 1.5),
                          borderRadius: BorderRadius.circular(10),
                        ),
                        child: Column(crossAxisAlignment: CrossAxisAlignment.center,
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            Text(widget.nickname,
                                style: const TextStyle(fontWeight: FontWeight.w700, color: AppColors.brandPink, fontSize: 11)),
                            const SizedBox(height: 4),
                            Center(
                              child: Text(bodyText.isEmpty ? '...' : bodyText,
                                  style: const TextStyle(fontSize: 13, height: 1.3),
                                  textAlign: TextAlign.center),
                            ),
                            if (tags.isNotEmpty) ...[
                              const SizedBox(height: 8),
                              Wrap(
                                spacing: 6, runSpacing: 4,
                                alignment: WrapAlignment.center,
                                children: tags.map((t) => Text('#$t',
                                    style: const TextStyle(color: AppColors.brandPink,
                                        fontWeight: FontWeight.w600, fontSize: 11))).toList(),
                              ),
                            ],
                          ]),
                      ),
                    ],
                  ),
                ),
                // 좌/우 탭 + 가운데 long-press(일시정지) 오버레이
                Positioned.fill(
                  child: Row(children: [
                    Expanded(
                      flex: 1,
                      child: GestureDetector(
                        behavior: HitTestBehavior.translucent,
                        onTap: _prev,
                        onLongPressStart: (_) => _togglePause(true),
                        onLongPressEnd: (_) => _togglePause(false),
                      ),
                    ),
                    Expanded(
                      flex: 1,
                      child: GestureDetector(
                        behavior: HitTestBehavior.translucent,
                        onLongPressStart: (_) => _togglePause(true),
                        onLongPressEnd: (_) => _togglePause(false),
                      ),
                    ),
                    Expanded(
                      flex: 1,
                      child: GestureDetector(
                        behavior: HitTestBehavior.translucent,
                        onTap: _next,
                        onLongPressStart: (_) => _togglePause(true),
                        onLongPressEnd: (_) => _togglePause(false),
                      ),
                    ),
                  ]),
                ),
              ]),
            );
          }),
        ]),
      ),
      actions: [
        TextButton(onPressed: () => Navigator.of(context).pop(), child: const Text('닫기')),
        ElevatedButton.icon(
          onPressed: () {
            Navigator.of(context).pop();
            final sid = s['song_id']?.toString() ?? '';
            if (sid.isNotEmpty) context.go(RoutePaths.songDetailOf(sid));
          },
          icon: const Icon(Icons.music_note),
          label: const Text('곡 페이지로'),
        ),
      ],
    );
  }
}

class _GradientSearchBar extends StatelessWidget {
  const _GradientSearchBar();
  static const _gradient = LinearGradient(
    begin: Alignment.centerLeft, end: Alignment.centerRight,
    colors: [Color(0xFFF72798), Color(0xFFEBF400)],
  );
  @override
  Widget build(BuildContext context) {
    final bg = Theme.of(context).scaffoldBackgroundColor;
    return Container(
      decoration: BoxDecoration(gradient: _gradient, borderRadius: BorderRadius.circular(28)),
      padding: const EdgeInsets.all(2),
      child: Container(
        decoration: BoxDecoration(color: bg, borderRadius: BorderRadius.circular(26)),
        padding: const EdgeInsets.all(2),
        child: Container(
          decoration: BoxDecoration(gradient: _gradient, borderRadius: BorderRadius.circular(24)),
          padding: const EdgeInsets.all(2),
          child: Container(
            decoration: BoxDecoration(color: bg, borderRadius: BorderRadius.circular(22)),
            padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 14),
            child: Row(
              children: [
                ShaderMask(
                  shaderCallback: (b) => _gradient.createShader(b),
                  child: const Icon(Icons.search, color: Colors.white, size: 22),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Text('오늘의 기분이나 문장을 입력하세요.',
                      style: TextStyle(color: Theme.of(context).colorScheme.onSurface.withOpacity(0.5), fontSize: 14)),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _Placeholder extends StatelessWidget {
  const _Placeholder({required this.tint});
  final Color tint;
  @override
  Widget build(BuildContext context) => Container(
        decoration: BoxDecoration(
          gradient: LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight,
              colors: [tint.withOpacity(0.85), tint.withOpacity(0.4)]),
        ),
        child: const Center(child: Icon(Icons.music_note, color: Colors.white, size: 36)),
      );
}
