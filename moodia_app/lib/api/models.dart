// lib/api/models.dart — D OpenAPI 응답 모델 (2026-05-09)

class Song {
  final String songId;
  final String title;
  final String? artistName;
  final String? albumName;
  final String? genre;
  final String? mood;
  final String? releasedDate;
  final int? bpm;
  final String? lyrics;

  Song({
    required this.songId,
    required this.title,
    this.artistName,
    this.albumName,
    this.genre,
    this.mood,
    this.releasedDate,
    this.bpm,
    this.lyrics,
  });

  factory Song.fromJson(Map<String, dynamic> j) => Song(
        songId: (j['song_id'] ?? j['songId'] ?? j['id'] ?? '').toString(),
        title: (j['title'] ?? j['label'] ?? '').toString(),
        artistName: j['artist_name'] ?? j['artistName'],
        albumName: j['album_name'] ?? j['albumName'],
        genre: j['genre'] ?? j['genre_name'],
        mood: j['mood'] ?? j['mood_label'],
        releasedDate: j['released_date'] ?? j['releasedDate'],
        bpm: j['bpm'] is int ? j['bpm'] : null,
        lyrics: j['lyrics'],
      );
}

class SongSummary {
  final String songId;
  final String title;
  final String? artist;
  final int? year;
  final String? mood;
  final int sentenceCount;
  final String? coverUrl;
  final String? matchedLyric;

  SongSummary({
    required this.songId,
    required this.title,
    this.artist,
    this.year,
    this.mood,
    this.sentenceCount = 0,
    this.coverUrl,
    this.matchedLyric,
  });

  factory SongSummary.fromJson(Map<String, dynamic> j) => SongSummary(
        songId: (j['song_id'] ?? '').toString(),
        title: (j['title'] ?? '').toString(),
        artist: j['artist'] as String?,
        year: j['year'] is int ? j['year'] as int : null,
        mood: j['mood'] as String?,
        sentenceCount: (j['sentence_count'] ?? 0) is int ? (j['sentence_count'] as int) : 0,
        coverUrl: j['cover_url'] as String?,
        matchedLyric: j['matched_lyric'] as String?,
      );
}

class GraphNode {
  final String nodeId;
  final String label;
  final String type;
  final Map<String, dynamic>? properties;

  GraphNode({required this.nodeId, required this.label, required this.type, this.properties});

  factory GraphNode.fromJson(Map<String, dynamic> j) => GraphNode(
        nodeId: (j['node_id'] ?? j['nodeId'] ?? '').toString(),
        label: (j['label'] ?? '').toString(),
        type: (j['type'] ?? 'Unknown').toString(),
        properties: j['properties'] is Map ? Map<String, dynamic>.from(j['properties']) : null,
      );
}

class GraphEdge {
  final String edgeId;
  final String source;
  final String target;
  final String type;

  GraphEdge({required this.edgeId, required this.source, required this.target, required this.type});

  factory GraphEdge.fromJson(Map<String, dynamic> j) => GraphEdge(
        edgeId: (j['edge_id'] ?? j['edgeId'] ?? '').toString(),
        source: (j['source'] ?? '').toString(),
        target: (j['target'] ?? '').toString(),
        type: (j['type'] ?? '').toString(),
      );
}

class SearchResult {
  final List<SongSummary> songs;
  final List<GraphNode> nodes;
  final List<GraphEdge> edges;
  final int total;
  final double queryTimeMs;

  SearchResult({
    required this.songs,
    required this.nodes,
    required this.edges,
    required this.total,
    required this.queryTimeMs,
  });

  factory SearchResult.fromJson(Map<String, dynamic> j) => SearchResult(
        songs: (j['songs'] as List? ?? []).map((x) => SongSummary.fromJson(x)).toList(),
        nodes: (j['nodes'] as List? ?? []).map((x) => GraphNode.fromJson(x)).toList(),
        edges: (j['edges'] as List? ?? []).map((x) => GraphEdge.fromJson(x)).toList(),
        total: (j['total'] ?? 0) as int,
        queryTimeMs: (j['query_time_ms'] ?? 0).toDouble(),
      );
}

class AutocompleteResult {
  final List<String> suggestions;
  final List<GraphNode> nodes;

  AutocompleteResult({required this.suggestions, required this.nodes});

  factory AutocompleteResult.fromJson(Map<String, dynamic> j) => AutocompleteResult(
        suggestions: List<String>.from(j['suggestions'] ?? []),
        nodes: (j['nodes'] as List? ?? []).map((x) => GraphNode.fromJson(x)).toList(),
      );
}

// ── 검색 추론 (오타 교정 + 연관 검색어) ───────────────────────────────────
class SuggestResult {
  final String query;
  final String? corrected;
  final List<String> candidates;
  final List<String> related;

  SuggestResult({required this.query, this.corrected, required this.candidates, required this.related});

  factory SuggestResult.fromJson(Map<String, dynamic> j) => SuggestResult(
        query: (j['query'] ?? '').toString(),
        corrected: j['corrected'] as String?,
        candidates: List<String>.from(j['candidates'] ?? []),
        related: List<String>.from(j['related'] ?? []),
      );
}

// ── 곡 상세 (메타+가사문장+감정분포) ──────────────────────────────────────
class SentenceWithMood {
  final int index;
  final String text;
  final String mood;
  final double confidence;

  SentenceWithMood({required this.index, required this.text, required this.mood, required this.confidence});

  factory SentenceWithMood.fromJson(Map<String, dynamic> j) => SentenceWithMood(
        index: (j['index'] ?? 0) as int,
        text: (j['text'] ?? '').toString(),
        mood: (j['mood'] ?? '').toString(),
        confidence: (j['confidence'] ?? 0.0).toDouble(),
      );
}

class MoodDistribution {
  final Map<String, int> counts;
  final Map<String, double> ratios;
  final String? dominant;

  MoodDistribution({required this.counts, required this.ratios, this.dominant});

  factory MoodDistribution.fromJson(Map<String, dynamic> j) => MoodDistribution(
        counts: (j['counts'] as Map? ?? {}).map((k, v) => MapEntry(k.toString(), (v as num).toInt())),
        ratios: (j['ratios'] as Map? ?? {}).map((k, v) => MapEntry(k.toString(), (v as num).toDouble())),
        dominant: j['dominant'] as String?,
      );
}

class SongDetail {
  final String songId;
  final String title;
  final String? artist;
  final int? year;
  final String? releaseDate;
  final String? album;
  final String? albumId;
  final String? artistId;
  final String? coverUrl;
  final List<String> composers;
  final List<String> lyricists;
  final List<String> genres;
  final String? fullLyrics;
  final List<SentenceWithMood> sentences;
  final MoodDistribution moodDistribution;

  SongDetail({
    required this.songId,
    required this.title,
    this.artist,
    this.year,
    this.releaseDate,
    this.album,
    this.albumId,
    this.artistId,
    this.coverUrl,
    required this.composers,
    required this.lyricists,
    required this.genres,
    this.fullLyrics,
    required this.sentences,
    required this.moodDistribution,
  });

  factory SongDetail.fromJson(Map<String, dynamic> j) => SongDetail(
        songId: (j['song_id'] ?? '').toString(),
        title: (j['title'] ?? '').toString(),
        artist: j['artist'] as String?,
        year: j['year'] is int ? j['year'] as int : null,
        releaseDate: j['release_date'] as String?,
        album: j['album'] as String?,
        albumId: j['album_id'] as String?,
        artistId: j['artist_id'] as String?,
        coverUrl: j['cover_url'] as String?,
        composers: List<String>.from(j['composers'] ?? []),
        lyricists: List<String>.from(j['lyricists'] ?? []),
        genres: List<String>.from(j['genres'] ?? []),
        fullLyrics: j['full_lyrics'] as String?,
        sentences: (j['sentences'] as List? ?? []).map((x) => SentenceWithMood.fromJson(x)).toList(),
        moodDistribution: MoodDistribution.fromJson(j['mood_distribution'] ?? {}),
      );
}
