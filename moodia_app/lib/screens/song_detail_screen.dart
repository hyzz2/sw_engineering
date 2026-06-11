import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../api/api_client.dart';
import '../api/models.dart';
import '../routes/route_paths.dart';
import '../theme/app_colors.dart';

/// 곡 상세 — 멜론 스타일 헤더(좌측 앨범 + 우측 메타) + 6감정 막대 +
///           통합 가사(감정 있는 문장은 30% 투명도 색상 하이라이트).
class SongDetailScreen extends StatefulWidget {
  const SongDetailScreen({super.key, required this.songId});
  final String songId;

  @override
  State<SongDetailScreen> createState() => _SongDetailScreenState();
}

class _SongDetailScreenState extends State<SongDetailScreen> {
  late final ApiClient _api;
  SongDetail? _detail;
  bool _loading = true;
  String? _error;
  bool _isFav = false;
  bool _favBusy = false;

  @override
  void initState() {
    super.initState();
    _api = ApiClient(baseUrl: kIsWeb ? '${Uri.base.origin}/v1' : 'http://localhost:8080/v1');
    _load();
  }

  Future<void> _load() async {
    try {
      final d = await _api.getSongDetail(widget.songId);
      bool fav = false;
      try { fav = await _api.isFavorite(widget.songId); } catch (_) {}
      if (!mounted) return;
      setState(() {
        _detail = d;
        _isFav = fav;
        _loading = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _error = e.toString();
        _loading = false;
      });
    }
  }

  Future<void> _shareStory() async {
    final result = await showDialog<({String message, List<String> tags})>(
      context: context,
      builder: (ctx) => _ShareStoryDialog(detail: _detail),
    );
    if (result == null) return;
    final combined = [
      result.message.trim(),
      ...result.tags.map((t) => '#$t'),
    ].where((s) => s.isNotEmpty).join(' ');
    try {
      await _api.postStory(songId: widget.songId, message: combined);
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('스토리에 공유되었습니다')));
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(
        backgroundColor: AppColors.brandPink,
        content: Text(e.toString().contains('401') ? '로그인 후 다시 시도하세요' : '공유 실패: $e'),
      ));
    }
  }

  Future<void> _addToPlaylist() async {
    try {
      final lists = await _api.listPlaylists();
      if (!mounted) return;
      final picked = await showDialog<int>(
        context: context,
        builder: (ctx) {
          return AlertDialog(
            title: const Text('플레이리스트에 추가'),
            content: SizedBox(
              width: 360,
              child: lists.isEmpty
                  ? const Padding(
                      padding: EdgeInsets.symmetric(vertical: 16),
                      child: Text('플레이리스트가 없습니다. 먼저 플레이리스트 페이지에서 만들어주세요.'),
                    )
                  : ListView.builder(
                      shrinkWrap: true,
                      itemCount: lists.length,
                      itemBuilder: (_, i) {
                        final p = lists[i];
                        return ListTile(
                          leading: const Icon(Icons.queue_music, color: AppColors.brandPink),
                          title: Text(p['name']?.toString() ?? ''),
                          subtitle: Text('${(p['song_ids'] as List?)?.length ?? 0}곡'
                              '${(p['emotion'] ?? '').toString().isNotEmpty ? ' · ${p['emotion']}' : ''}'),
                          onTap: () => Navigator.of(ctx).pop((p['id'] ?? 0) as int),
                        );
                      },
                    ),
            ),
            actions: [
              TextButton(onPressed: () => Navigator.of(ctx).pop(), child: const Text('닫기')),
              TextButton(onPressed: () {
                Navigator.of(ctx).pop();
                context.go(RoutePaths.playlist);
              }, child: const Text('새로 만들기')),
            ],
          );
        },
      );
      if (picked != null && picked > 0 && mounted) {
        await _api.addSongToPlaylist(picked, widget.songId);
        if (mounted) ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('플레이리스트에 추가되었습니다')));
      }
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(
        backgroundColor: AppColors.brandPink,
        content: Text(e.toString().contains('401') ? '로그인 후 다시 시도하세요' : '추가 실패: $e'),
      ));
    }
  }

  Future<void> _toggleFav() async {
    if (_favBusy) return;
    setState(() => _favBusy = true);
    final wasFav = _isFav;
    setState(() => _isFav = !wasFav);  // optimistic
    try {
      if (wasFav) {
        await _api.removeFavorite(widget.songId);
      } else {
        await _api.addFavorite(widget.songId);
      }
    } catch (e) {
      if (mounted) {
        setState(() => _isFav = wasFav);
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(
          backgroundColor: AppColors.brandPink,
          content: Text('좋아요 처리 실패: $e'),
        ));
      }
    } finally {
      if (mounted) setState(() => _favBusy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        leading: BackButton(onPressed: () => context.go(RoutePaths.home)),
        title: Text(_detail?.title ?? widget.songId),
        actions: [
          IconButton(
            icon: const Icon(Icons.share_outlined),
            tooltip: '스토리로 공유 (24시간)',
            onPressed: _shareStory,
          ),
          IconButton(
            icon: const Icon(Icons.playlist_add),
            tooltip: '플레이리스트에 추가',
            onPressed: _addToPlaylist,
          ),
          IconButton(
            icon: Icon(_isFav ? Icons.favorite : Icons.favorite_border,
                color: _isFav ? AppColors.brandPink : null),
            onPressed: _toggleFav,
          ),
        ],
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(
                  child: Padding(
                    padding: const EdgeInsets.all(24),
                    child: Text('로드 실패: $_error',
                        style: const TextStyle(color: AppColors.brandPink)),
                  ),
                )
              : ListView(
                  padding: EdgeInsets.zero,
                  children: [
                    _HeaderWithMoodSide(detail: _detail!),
                    const Divider(height: 1),
                    _HashtagRow(detail: _detail!),
                    const Divider(height: 1),
                    _UnifiedLyrics(detail: _detail!),
                  ],
                ),
    );
  }
}

/// 좌측: 멜론 스타일 헤더 (앨범 + 메타) | 우측: 6감정 분포 막대.
/// 좁은 화면에서는 자동으로 위·아래로 쌓임.
class _HeaderWithMoodSide extends StatelessWidget {
  const _HeaderWithMoodSide({required this.detail});
  final SongDetail detail;
  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (ctx, c) {
        final wide = c.maxWidth >= 720;
        final left = _MelonStyleHeader(detail: detail);
        final right = Padding(
          padding: const EdgeInsets.fromLTRB(8, 20, 20, 16),
          child: _MoodBars(dist: detail.moodDistribution),
        );
        if (!wide) {
          return Column(children: [left, const Divider(height: 1), right]);
        }
        return IntrinsicHeight(
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(flex: 5, child: left),
              const VerticalDivider(width: 1),
              Expanded(flex: 5, child: right),
            ],
          ),
        );
      },
    );
  }
}

// ── 멜론 스타일 헤더 (좌측 앨범 + 우측 메타) ─────────────────────────────
class _MelonStyleHeader extends StatelessWidget {
  const _MelonStyleHeader({required this.detail});
  final SongDetail detail;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Padding(
      padding: const EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // 좌측: 앨범 이미지
              ClipRRect(
                borderRadius: BorderRadius.circular(8),
                child: SizedBox(
                  width: 140,
                  height: 140,
                  child: detail.coverUrl != null
                      ? Image.network(
                          _absUrl(detail.coverUrl!),
                          fit: BoxFit.cover,
                          errorBuilder: (_, __, ___) => Container(
                            color: AppColors.brandPink.withOpacity(0.15),
                            child: const Icon(Icons.music_note, size: 48, color: AppColors.brandPink),
                          ),
                        )
                      : Container(
                          color: AppColors.brandPink.withOpacity(0.15),
                          child: const Icon(Icons.music_note, size: 48, color: AppColors.brandPink),
                        ),
                ),
              ),
              const SizedBox(width: 16),
              // 우측: 제목 + 아티스트
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      detail.title,
                      style: TextStyle(
                        fontSize: 20,
                        fontWeight: FontWeight.bold,
                        color: theme.colorScheme.onSurface,
                      ),
                    ),
                    const SizedBox(height: 6),
                    InkWell(
                      onTap: detail.artistId != null
                          ? () => context.go(RoutePaths.artistOf(detail.artistId!))
                          : null,
                      child: Text(
                        detail.artist ?? '',
                        style: TextStyle(
                          fontSize: 14,
                          color: AppColors.brandPink,
                          fontWeight: FontWeight.w600,
                          decoration: detail.artistId != null ? TextDecoration.underline : null,
                        ),
                      ),
                    ),
                    if (detail.moodDistribution.dominant != null) ...[
                      const SizedBox(height: 10),
                      Container(
                        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 3),
                        decoration: BoxDecoration(
                          color: _moodColor(detail.moodDistribution.dominant).withOpacity(0.15),
                          borderRadius: BorderRadius.circular(10),
                        ),
                        child: Text(
                          '주된 감정: ${detail.moodDistribution.dominant}',
                          style: TextStyle(
                            color: _moodColor(detail.moodDistribution.dominant),
                            fontSize: 12,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                      ),
                    ],
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
          // 메타데이터 (key-value rows, 멜론 스타일)
          _MetaTable(detail: detail),
        ],
      ),
    );
  }
}

class _MetaTable extends StatelessWidget {
  const _MetaTable({required this.detail});
  final SongDetail detail;

  @override
  Widget build(BuildContext context) {
    final rows = <_KV>[
      if (detail.album != null)
        _KV('앨범', detail.album!, link: detail.albumId != null ? RoutePaths.albumOf(detail.albumId!) : null),
      if (detail.releaseDate != null)
        _KV('발매일', detail.releaseDate!)
      else if (detail.year != null)
        _KV('발매일', '${detail.year}'),
      if (detail.genres.isNotEmpty) _KV('장르', detail.genres.join(', ')),
      if (detail.composers.isNotEmpty) _KV('작곡', detail.composers.join(', ')),
      if (detail.lyricists.isNotEmpty) _KV('작사', detail.lyricists.join(', ')),
    ];
    if (rows.isEmpty) return const SizedBox.shrink();
    final onSurface = Theme.of(context).colorScheme.onSurface;
    final labelColor = onSurface.withOpacity(0.6);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: rows.map((r) => Padding(
        padding: const EdgeInsets.symmetric(vertical: 3),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            SizedBox(width: 60, child: Text(r.k, style: TextStyle(color: labelColor, fontSize: 13))),
            Expanded(
              child: r.link != null
                  ? InkWell(
                      onTap: () => context.go(r.link!),
                      child: Text(r.v, style: const TextStyle(
                          fontSize: 13, color: AppColors.brandPink,
                          fontWeight: FontWeight.w600, decoration: TextDecoration.underline)),
                    )
                  : Text(r.v, style: TextStyle(fontSize: 13, color: onSurface)),
            ),
          ],
        ),
      )).toList(),
    );
  }
}

class _KV {
  const _KV(this.k, this.v, {this.link});
  final String k;
  final String v;
  final String? link;
}

// ── 6감정 분포 막대 ─────────────────────────────────────────────────────
class _MoodBars extends StatelessWidget {
  const _MoodBars({required this.dist});
  final MoodDistribution dist;
  static const _order = ['기쁨', '슬픔', '분노', '불안', '상처', '당황'];

  @override
  Widget build(BuildContext context) {
    if (dist.counts.isEmpty) return const SizedBox.shrink();
    final total = dist.counts.values.fold<int>(0, (a, b) => a + b);
    return Padding(
      padding: const EdgeInsets.fromLTRB(20, 16, 20, 16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              const Icon(Icons.bar_chart, size: 18, color: AppColors.brandPink),
              const SizedBox(width: 6),
              Text('가사 전체 감정 분포 (총 $total문장)',
                  style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14)),
            ],
          ),
          const SizedBox(height: 10),
          ..._order.map((m) {
            final cnt = dist.counts[m] ?? 0;
            final ratio = total > 0 ? cnt / total : 0.0;
            return Padding(
              padding: const EdgeInsets.symmetric(vertical: 4),
              child: Row(
                children: [
                  SizedBox(width: 36, child: Text(m, style: TextStyle(color: _moodColor(m), fontWeight: FontWeight.w600, fontSize: 13))),
                  Expanded(
                    child: ClipRRect(
                      borderRadius: BorderRadius.circular(6),
                      child: LinearProgressIndicator(
                        value: ratio,
                        minHeight: 12,
                        backgroundColor: Colors.grey.shade200,
                        valueColor: AlwaysStoppedAnimation(_moodColor(m)),
                      ),
                    ),
                  ),
                  const SizedBox(width: 8),
                  SizedBox(
                    width: 56,
                    child: Text(
                      '${(ratio * 100).toStringAsFixed(0)}% ($cnt)',
                      style: const TextStyle(fontSize: 11, color: Colors.black54),
                      textAlign: TextAlign.right,
                    ),
                  ),
                ],
              ),
            );
          }),
        ],
      ),
    );
  }
}

// ── 통합 가사 (감정 있는 문장은 30% 투명도 하이라이트) ──────────────────
class _UnifiedLyrics extends StatelessWidget {
  const _UnifiedLyrics({required this.detail});
  final SongDetail detail;

  @override
  Widget build(BuildContext context) {
    final lyrics = detail.fullLyrics;
    if (lyrics == null || lyrics.trim().isEmpty) {
      return const Padding(
        padding: EdgeInsets.all(20),
        child: Center(child: Text('가사 정보가 없습니다.')),
      );
    }
    // sentence text → mood lookup
    final moodMap = <String, SentenceWithMood>{
      for (final s in detail.sentences) s.text.trim(): s,
    };
    final lines = lyrics.split(RegExp(r'\r?\n'));

    return Padding(
      padding: const EdgeInsets.fromLTRB(20, 8, 20, 24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: const [
              Icon(Icons.lyrics, size: 18, color: AppColors.brandPink),
              SizedBox(width: 6),
              Text('가사', style: TextStyle(fontWeight: FontWeight.w700, fontSize: 14)),
            ],
          ),
          const SizedBox(height: 12),
          ...lines.map((raw) {
            final t = raw.trim();
            if (t.isEmpty) return const SizedBox(height: 10);
            final sm = moodMap[t];
            // 감정 매칭이 있든 없든 모든 라인을 단어별 클릭 가능하게
            final color = sm != null ? _moodColor(sm.mood) : Colors.transparent;
            return Padding(
              padding: const EdgeInsets.symmetric(vertical: 2),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.center,
                children: [
                  Flexible(
                    child: _ClickableLyricLine(raw: raw, color: color, highlight: sm != null),
                  ),
                  if (sm != null) ...[
                    const SizedBox(width: 8),
                    Text(sm.mood, style: TextStyle(color: _moodColor(sm.mood), fontSize: 11, fontWeight: FontWeight.bold)),
                  ],
                ],
              ),
            );
          }),
        ],
      ),
    );
  }
}

/// 곡/아티스트/앨범/장르/감정 + 가사 빈출 단어 → 해시태그 칩 row.
class _HashtagRow extends StatelessWidget {
  const _HashtagRow({required this.detail});
  final SongDetail detail;

  static final _stop = {'그', '내', '날', '넌', '난', '난난', '너', '나', '것', '거', '수',
        '왜', '더', '못', '잘', '또', '다', '걸', '곳', '땐', '듯', '말'};

  List<String> _topLyricKeywords(String? lyrics, int top) {
    if (lyrics == null || lyrics.isEmpty) return [];
    final freq = <String, int>{};
    for (final raw in lyrics.split(RegExp(r'[\s,.\?!"\(\)\[\]、。·:;]+'))) {
      final w = raw.trim();
      if (w.length < 2 || _stop.contains(w)) continue;
      freq[w] = (freq[w] ?? 0) + 1;
    }
    final entries = freq.entries.toList()
      ..sort((a, b) => b.value.compareTo(a.value));
    return entries.take(top).map((e) => e.key).toList();
  }

  @override
  Widget build(BuildContext context) {
    final tags = <String>[];
    if (detail.title.isNotEmpty) tags.add(detail.title);
    if (detail.artist != null) tags.add(detail.artist!);
    if (detail.album != null) tags.add(detail.album!);
    tags.addAll(detail.genres);
    if (detail.moodDistribution.dominant != null) tags.add(detail.moodDistribution.dominant!);
    tags.addAll(_topLyricKeywords(detail.fullLyrics, 6));
    if (tags.isEmpty) return const SizedBox.shrink();

    return Padding(
      padding: const EdgeInsets.fromLTRB(20, 12, 20, 12),
      child: Wrap(
        spacing: 6,
        runSpacing: 6,
        children: tags.map((t) => InkWell(
          onTap: () => context.go('${RoutePaths.search}?q=${Uri.encodeComponent(t)}'),
          borderRadius: BorderRadius.circular(14),
          child: Container(
            padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
            decoration: BoxDecoration(
              color: AppColors.brandPink.withOpacity(0.10),
              border: Border.all(color: AppColors.brandPink.withOpacity(0.4)),
              borderRadius: BorderRadius.circular(14),
            ),
            child: Text('#$t', style: const TextStyle(
                color: AppColors.brandPink, fontSize: 12, fontWeight: FontWeight.w600)),
          ),
        )).toList(),
      ),
    );
  }
}

/// 스토리 작성 다이얼로그 — 메시지 + 해시태그(Enter로 추가) 입력.
class _ShareStoryDialog extends StatefulWidget {
  const _ShareStoryDialog({required this.detail});
  final SongDetail? detail;
  @override
  State<_ShareStoryDialog> createState() => _ShareStoryDialogState();
}

class _ShareStoryDialogState extends State<_ShareStoryDialog> {
  final _msg = TextEditingController();
  final _tagInput = TextEditingController();
  final _tags = <String>[];

  @override
  void dispose() { _msg.dispose(); _tagInput.dispose(); super.dispose(); }

  void _addTag() {
    final raw = _tagInput.text.trim().replaceAll(RegExp(r'^#+'), '');
    if (raw.isEmpty) return;
    if (!_tags.contains(raw)) {
      setState(() {
        _tags.add(raw);
        _tagInput.clear();
      });
    } else {
      _tagInput.clear();
    }
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: const Text('스토리로 공유'),
      content: SizedBox(
        width: 380,
        child: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(widget.detail?.title ?? '', style: const TextStyle(fontWeight: FontWeight.w700)),
              Text(widget.detail?.artist ?? '', style: const TextStyle(color: Colors.black54)),
              const SizedBox(height: 12),
              TextField(
                controller: _msg,
                maxLength: 200,
                maxLines: 3,
                decoration: const InputDecoration(
                  labelText: '한마디 (선택)', border: OutlineInputBorder(),
                  hintText: '이 곡에 대한 감정/메시지를 남겨보세요',
                ),
              ),
              const SizedBox(height: 8),
              TextField(
                controller: _tagInput,
                textInputAction: TextInputAction.done,
                onSubmitted: (_) => _addTag(),
                decoration: InputDecoration(
                  labelText: '해시태그',
                  hintText: '단어 입력 후 Enter',
                  border: const OutlineInputBorder(),
                  prefixText: '#',
                  suffixIcon: IconButton(icon: const Icon(Icons.add), onPressed: _addTag),
                ),
              ),
              if (_tags.isNotEmpty) ...[
                const SizedBox(height: 8),
                Wrap(
                  spacing: 6, runSpacing: 4,
                  children: _tags.map((t) => Chip(
                    label: Text('#$t'),
                    backgroundColor: AppColors.brandPink.withOpacity(0.10),
                    labelStyle: const TextStyle(color: AppColors.brandPink, fontSize: 12),
                    deleteIcon: const Icon(Icons.close, size: 14),
                    onDeleted: () => setState(() => _tags.remove(t)),
                  )).toList(),
                ),
              ],
              const SizedBox(height: 8),
              const Text('· 24시간 동안 팔로워에게 공유됩니다',
                  style: TextStyle(fontSize: 11, color: Colors.black54)),
            ],
          ),
        ),
      ),
      actions: [
        TextButton(onPressed: () => Navigator.of(context).pop(), child: const Text('취소')),
        ElevatedButton(
          onPressed: () => Navigator.of(context).pop((message: _msg.text, tags: _tags)),
          child: const Text('공유'),
        ),
      ],
    );
  }
}

/// 라인을 단어 단위로 쪼개 각 단어에 탭 핸들러 (KG 키워드 검색).
class _ClickableLyricLine extends StatefulWidget {
  const _ClickableLyricLine({required this.raw, required this.color, this.highlight = true});
  final String raw;
  final Color color;
  final bool highlight;

  @override
  State<_ClickableLyricLine> createState() => _ClickableLyricLineState();
}

class _ClickableLyricLineState extends State<_ClickableLyricLine> {
  final List<TapGestureRecognizer> _recognizers = [];

  @override
  void dispose() {
    for (final r in _recognizers) { r.dispose(); }
    super.dispose();
  }

  static final _splitRe = RegExp(r'(\s+|[,.\?!"\(\)\[\]、。·:;])');

  @override
  Widget build(BuildContext context) {
    final spans = <TextSpan>[];
    final tokens = widget.raw.split(_splitRe);
    final delims = _splitRe.allMatches(widget.raw).map((m) => m.group(0) ?? '').toList();
    final highlight = widget.highlight;
    int di = 0;
    for (int i = 0; i < tokens.length; i++) {
      final tok = tokens[i];
      final clean = tok.trim();
      if (clean.length >= 2) {
        // 클릭 가능한 단어 (모든 라인에서 작동)
        final r = TapGestureRecognizer()
          ..onTap = () => context.go('${RoutePaths.search}?q=${Uri.encodeComponent(clean)}');
        _recognizers.add(r);
        spans.add(TextSpan(
          text: tok,
          style: TextStyle(
            color: Colors.black87,
            background: highlight ? (Paint()..color = widget.color.withOpacity(0.30)) : null,
            decoration: TextDecoration.underline,
            decorationColor: highlight ? widget.color : AppColors.brandPink,
            decorationStyle: TextDecorationStyle.dotted,
            decorationThickness: 1.5,
          ),
          recognizer: r,
        ));
      } else if (tok.isNotEmpty) {
        spans.add(TextSpan(
          text: tok,
          style: TextStyle(
            color: Colors.black87,
            background: highlight ? (Paint()..color = widget.color.withOpacity(0.30)) : null,
          ),
        ));
      }
      if (di < delims.length) {
        spans.add(TextSpan(text: delims[di]));
        di++;
      }
    }
    return Text.rich(
      TextSpan(style: const TextStyle(fontSize: 15, height: 1.5), children: spans),
    );
  }
}

String _absUrl(String url) =>
    url.startsWith('http') ? url : (kIsWeb ? '${Uri.base.origin}$url' : 'http://localhost:8080$url');

Color _moodColor(String? mood) {
  switch (mood) {
    case '기쁨':
      return const Color(0xFFE5B900);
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
