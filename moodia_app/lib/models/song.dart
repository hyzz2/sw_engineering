/// Song 모델 (Placeholder)
///
/// D 백엔드 OpenAPI 스키마 확정 후 실제 필드로 교체.
/// A 온톨로지의 Song 클래스(PERFORMED_BY / IN_ALBUM / HAS_GENRE / HAS_MOOD 등) 대응.
///
/// 생성 방식:
///   - D가 openapi.yaml 확정 → json_serializable 또는 freezed로 자동 생성 예정
///   - 현재는 수기 placeholder
class Song {
  const Song({
    required this.id,
    required this.title,
    required this.artistName,
    this.albumTitle,
    this.albumArtUrl,
    this.genre,
    this.bpm,
    this.moods = const [],
    this.lyricsThemes = const [],
    this.releaseYear,
  });

  /// KG 내 고유 식별자 (RDF subject URI 또는 MusicBrainz ID)
  final String id;

  final String title;
  final String artistName;
  final String? albumTitle;
  final String? albumArtUrl;
  final String? genre;

  /// 분당 비트 수
  final int? bpm;

  /// 감정 태그 목록 (예: ['행복', '설렘'])
  final List<String> moods;

  /// 가사 테마 목록 (예: ['사랑', '이별'])
  final List<String> lyricsThemes;

  final int? releaseYear;

  factory Song.fromJson(Map<String, dynamic> json) {
    return Song(
      id: json['id'] as String,
      title: json['title'] as String,
      artistName: json['artist_name'] as String,
      albumTitle: json['album_title'] as String?,
      albumArtUrl: json['album_art_url'] as String?,
      genre: json['genre'] as String?,
      bpm: json['bpm'] as int?,
      moods: (json['moods'] as List<dynamic>?)
              ?.map((e) => e as String)
              .toList() ??
          [],
      lyricsThemes: (json['lyrics_themes'] as List<dynamic>?)
              ?.map((e) => e as String)
              .toList() ??
          [],
      releaseYear: json['release_year'] as int?,
    );
  }

  Map<String, dynamic> toJson() => {
        'id': id,
        'title': title,
        'artist_name': artistName,
        'album_title': albumTitle,
        'album_art_url': albumArtUrl,
        'genre': genre,
        'bpm': bpm,
        'moods': moods,
        'lyrics_themes': lyricsThemes,
        'release_year': releaseYear,
      };
}
