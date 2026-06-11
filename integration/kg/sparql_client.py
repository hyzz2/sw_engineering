"""
A 에이전트 SPARQL 엔드포인트 클라이언트 (실데이터 v2).

KG 네임스페이스:
    PREFIX ms:  <http://music-search.org/ontology#>     -- 클래스/속성/관계
    PREFIX msd: <http://music-search.org/data/>         -- 인스턴스 데이터

보안 원칙:
- 사용자 입력은 SPARQL 문자열에 직접 concat하지 않는다 (이스케이프 후 리터럴로만 사용).
- read-only SELECT만 호출.
"""

import time
import difflib
from collections import Counter
from typing import Optional

import httpx

from api.config import settings
from api.schemas.search import SearchResult, AutocompleteResult
from api.schemas.song import (
    GraphNode,
    GraphEdge,
    SongSummary,
    SongDetail,
    SentenceWithMood,
    MoodDistribution,
    SuggestResult,
)

_PREFIXES = """
PREFIX ms:   <http://music-search.org/ontology#>
PREFIX msd:  <http://music-search.org/data/>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX xsd:  <http://www.w3.org/2001/XMLSchema#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
"""

_MOOD_KO = {
    "mood_anger": "분노",
    "mood_sad": "슬픔",
    "mood_anxiety": "불안",
    "mood_hurt": "상처",
    "mood_embarrassed": "당황",
    "mood_joy": "기쁨",
}

# 자연어 키워드 → mood 매핑 (KG 기반 추론 검색용)
_NL_MOOD_LEXICON = {
    "슬픔": ["슬픈", "슬픔", "슬퍼", "우울", "쓸쓸", "외로", "눈물", "이별", "헤어진", "헤어졌"],
    "분노": ["화난", "화나", "분노", "짜증", "빡친", "열받"],
    "기쁨": ["기쁜", "기쁨", "행복", "신나", "신난", "즐거", "설레", "들뜬"],
    "불안": ["불안", "걱정", "두려", "초조"],
    "상처": ["상처", "아픈", "아파", "괴로"],
    "당황": ["당황", "부끄", "민망"],
}
_NL_STOPWORDS = {
    "노래", "음악", "곡", "들을", "들려", "들려줘", "들려주", "원해", "원합", "찾아", "추천",
    "해줘", "주세요", "해주세요", "싶어", "싶다", "들어", "들어요", "들고", "듣고", "있는",
    "그런", "이런", "저런", "할", "할까", "면서", "라서", "해서", "그래서", "하고", "하면",
    "느낌", "분위기", "들으면서", "들을때", "들을까", "필요해", "필요",
}


import re as _re
_YEAR_RE = _re.compile(r'(?:^|\s)(19\d{2}|20\d{2})(?:년|년대)?(?=$|\s)')
_MONTH_RE = _re.compile(r'(?:^|\s)(\d{1,2})월(?=$|\s)')


def parse_nl_query(q: str):
    """자연어 질의 → (정제된 keyword, [mood 라벨], year, month).
    예: '2020년 슬픈 노래' → ('', ['슬픔'], 2020, None)
        '아이유 5월 발매' → ('아이유 발매', [], None, 5)
    """
    if not q:
        return "", [], None, None

    # 연도 추출
    year = None
    qpad = ' ' + q + ' '
    ym = _YEAR_RE.search(qpad)
    if ym:
        year = int(ym.group(1))
        qpad = qpad.replace(ym.group(0), ' ')

    # 월 추출
    month = None
    mm = _MONTH_RE.search(qpad)
    if mm:
        v = int(mm.group(1))
        if 1 <= v <= 12:
            month = v
            qpad = qpad.replace(mm.group(0), ' ')

    q = qpad.strip()
    q_low = q.lower()
    moods: list[str] = []
    for mood, keywords in _NL_MOOD_LEXICON.items():
        if any(kw in q_low for kw in keywords) and mood not in moods:
            moods.append(mood)

    leftovers = []
    mood_keywords = []
    for ks in _NL_MOOD_LEXICON.values():
        mood_keywords.extend(ks)
    for tok in q.split():
        if tok in _NL_STOPWORDS:
            continue
        cleaned = tok
        for mk in mood_keywords:
            cleaned = cleaned.replace(mk, "")
        cleaned = cleaned.strip()
        if len(cleaned) >= 2 and cleaned not in _NL_STOPWORDS:
            leftovers.append(cleaned)
    return " ".join(leftovers).strip(), moods, year, month


# ── 공통 ────────────────────────────────────────────────────────────────────

def _escape(s: str) -> str:
    return str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


async def _execute_sparql(query: str) -> dict:
    async with httpx.AsyncClient(timeout=settings.sparql_timeout_seconds) as client:
        response = await client.get(
            settings.sparql_endpoint,
            params={"query": query},
            headers={"Accept": "application/sparql-results+json"},
        )
        response.raise_for_status()
        return response.json()


def _v(b: dict, key: str) -> Optional[str]:
    n = b.get(key)
    return n.get("value") if n else None


def _short_id(uri: str) -> str:
    """URI → 마지막 segment (예: msd:song_32183386 → song_32183386)."""
    if not uri:
        return ""
    return uri.rsplit("/", 1)[-1].rsplit("#", 1)[-1]


def _mood_ko(uri: Optional[str]) -> Optional[str]:
    if not uri:
        return None
    sid = _short_id(uri)
    return _MOOD_KO.get(sid)


def _to_proxy_cover(melon_url: Optional[str]) -> Optional[str]:
    """Melon CDN URL → 같은 origin proxy `/v1/cover?u=<encoded>` (Chrome ORB 우회).
    real og:image URL을 그대로 전달 (timestamp suffix 등 보존)."""
    if not melon_url or not melon_url.startswith("http"):
        return melon_url
    from urllib.parse import quote
    return f"/v1/cover?u={quote(melon_url, safe='')}"


# ── 검색 ────────────────────────────────────────────────────────────────────

async def search_songs(
    keyword: str,
    year: Optional[int] = None,
    month: Optional[int] = None,
    genre: Optional[str] = None,
    mood: Optional[str] = None,
    artist: Optional[str] = None,
    album: Optional[str] = None,
    limit: int = 20,
    offset: int = 0,
) -> SearchResult:
    """KG 기반 추론 검색 — 자연어→mood/연도/월 추출 + 제목·아티스트·가사본문 매칭."""
    start = time.monotonic()

    # 자연어 인텐트 추출 (mood + year + month 자동, keyword 정제)
    refined_kw, nl_moods, nl_year, nl_month = parse_nl_query(keyword)
    if nl_moods and not mood:
        mood = nl_moods[0]
    if nl_year and not year:
        year = nl_year
    if nl_month and not month:
        month = nl_month
    if refined_kw:
        keyword = refined_kw
    else:
        keyword = ""

    safe_kw = _escape(keyword)

    filters: list[str] = []
    if keyword:
        filters.append(
            f'FILTER(CONTAINS(LCASE(STR(?title)), LCASE("{safe_kw}")) '
            f'|| CONTAINS(LCASE(STR(?artistName)), LCASE("{safe_kw}")) '
            f'|| CONTAINS(LCASE(STR(?fullLyrics)), LCASE("{safe_kw}")))'
        )
    if mood is not None:
        # 한국어 라벨 → URI suffix 매핑 (역색인)
        ko_to_uri = {v: k for k, v in _MOOD_KO.items()}
        mood_uri = ko_to_uri.get(mood, "")
        if mood_uri:
            filters.append(f'FILTER(STRENDS(STR(?moodNode), "{mood_uri}"))')
    if artist is not None:
        filters.append(f'FILTER(CONTAINS(LCASE(STR(?artistName)), LCASE("{_escape(artist)}")))')

    year_filter = f"FILTER(YEAR(?releasedDate) = {int(year)})" if year else ""
    month_filter = f"FILTER(MONTH(?releasedDate) = {int(month)})" if month else ""
    filter_block = "\n  ".join(filters)

    query = f"""{_PREFIXES}
SELECT DISTINCT ?song ?title ?artistName ?releasedDate ?moodNode ?coverUrl ?fullLyrics
WHERE {{
  ?song a ms:Song ;
        ms:title ?title ;
        ms:performedBy ?artistNode .
  ?artistNode ms:artistName ?artistName .
  OPTIONAL {{ ?song ms:releasedDate ?releasedDate . }}
  OPTIONAL {{ ?song ms:hasMood ?moodNode . }}
  OPTIONAL {{ ?song ms:albumCoverUrl ?coverUrl . }}
  OPTIONAL {{ ?song ms:lyrics ?fullLyrics . }}
  {filter_block}
  {year_filter}
  {month_filter}
}}
LIMIT {int(limit)}
OFFSET {int(offset)}
"""

    try:
        raw = await _execute_sparql(query)
        bindings = raw.get("results", {}).get("bindings", [])
    except Exception:
        bindings = []

    # 곡 단위로 집계 (mood 여러 개일 수 있음 → 첫번째만)
    by_song: dict[str, dict] = {}
    for b in bindings:
        song_uri = _v(b, "song") or ""
        if not song_uri:
            continue
        if song_uri not in by_song:
            year_v = _v(b, "releasedDate")
            year_int = int(year_v[:4]) if year_v else None
            # 키워드가 가사에 매칭되면 매칭된 한 줄 추출 (snippet)
            matched_lyric = None
            if keyword:
                full_lyric = _v(b, "fullLyrics") or ""
                kw_low = keyword.lower()
                for line in full_lyric.split("\n"):
                    if kw_low in line.lower() and 2 <= len(line.strip()) <= 80:
                        matched_lyric = line.strip()
                        break
            by_song[song_uri] = {
                "song_id": _short_id(song_uri),
                "title": _v(b, "title") or "Untitled",
                "artist": _v(b, "artistName"),
                "year": year_int,
                "mood": _mood_ko(_v(b, "moodNode")),
                "cover_url": _to_proxy_cover(_v(b, "coverUrl")),
                "matched_lyric": matched_lyric,
            }

    # 문장 수 한 번에 조회
    if by_song:
        ids_clause = " ".join(f"msd:{sid}" for sid in (info["song_id"] for info in by_song.values()))
        cnt_q = f"""{_PREFIXES}
SELECT ?song (COUNT(?ls) AS ?n) WHERE {{
  VALUES ?song {{ {ids_clause} }}
  OPTIONAL {{ ?ls ms:partOf ?song . }}
}} GROUP BY ?song
"""
        try:
            cnt_raw = await _execute_sparql(cnt_q)
            for b in cnt_raw.get("results", {}).get("bindings", []):
                uri = _v(b, "song") or ""
                if uri in by_song:
                    by_song[uri]["sentence_count"] = int(_v(b, "n") or 0)
        except Exception:
            pass

    songs = [SongSummary(**v) for v in by_song.values()]
    nodes = [
        GraphNode(
            node_id=uri,
            label=info["title"],
            type="Song",
            properties={"artist": info["artist"], "year": info["year"], "mood": info["mood"]},
        )
        for uri, info in by_song.items()
    ]
    elapsed_ms = (time.monotonic() - start) * 1000
    return SearchResult(
        songs=songs,
        nodes=nodes,
        edges=[],
        total=len(songs),
        query_time_ms=round(elapsed_ms, 2),
    )


# ── 자동완성 ────────────────────────────────────────────────────────────────

async def autocomplete_nodes(prefix: str, limit: int = 10) -> AutocompleteResult:
    """곡 제목 + 아티스트명 자동완성 (CONTAINS, prefix-match 우선)."""
    safe_p = _escape(prefix)
    query = f"""{_PREFIXES}
SELECT DISTINCT ?node ?label ?type
WHERE {{
  {{ ?node a ms:Song ; ms:title ?label . BIND("Song" AS ?type) }} UNION
  {{ ?node a ms:Artist ; ms:artistName ?label . BIND("Artist" AS ?type) }}
  FILTER(CONTAINS(LCASE(STR(?label)), LCASE("{safe_p}")))
}}
LIMIT {int(limit) * 3}
"""
    try:
        raw = await _execute_sparql(query)
        bindings = raw.get("results", {}).get("bindings", [])
    except Exception:
        bindings = []

    # prefix-match를 앞으로
    items = [(_v(b, "label") or "", _v(b, "node") or "", _v(b, "type") or "") for b in bindings]
    items.sort(key=lambda x: (not x[0].lower().startswith(prefix.lower()), len(x[0])))
    items = items[: int(limit)]

    suggestions = [lbl for lbl, _, _ in items if lbl]
    nodes = [GraphNode(node_id=uri, label=lbl, type=t, properties={}) for lbl, uri, t in items]
    return AutocompleteResult(suggestions=suggestions, nodes=nodes)


# ── 그래프 탐색 (1-hop) ─────────────────────────────────────────────────────

async def explore_graph(node_id: str, depth: int = 1, relation: Optional[str] = None) -> SearchResult:
    """1-hop 이웃 노드 + 엣지 (depth는 의미상 1로 고정)."""
    start = time.monotonic()
    safe = node_id.replace("<", "").replace(">", "")
    query = f"""{_PREFIXES}
SELECT ?rel ?neighbor ?neighborLabel ?neighborType WHERE {{
  VALUES ?startNode {{ <{safe}> }}
  ?startNode ?rel ?neighbor .
  FILTER(isIRI(?neighbor))
  OPTIONAL {{ ?neighbor rdfs:label ?neighborLabel }}
  OPTIONAL {{ ?neighbor a ?neighborType }}
}}
LIMIT 100
"""
    try:
        raw = await _execute_sparql(query)
        bindings = raw.get("results", {}).get("bindings", [])
    except Exception:
        bindings = []

    nodes: list[GraphNode] = [GraphNode(node_id=safe, label=_short_id(safe), type="Center", properties={})]
    edges: list[GraphEdge] = []
    seen: set[str] = {safe}
    for i, b in enumerate(bindings):
        nb = _v(b, "neighbor") or ""
        rel = _v(b, "rel") or ""
        rel_name = _short_id(rel)
        if nb and nb not in seen:
            seen.add(nb)
            t_uri = _v(b, "neighborType") or ""
            nodes.append(
                GraphNode(
                    node_id=nb,
                    label=(_v(b, "neighborLabel") or _short_id(nb)),
                    type=_short_id(t_uri) or "Unknown",
                    properties={},
                )
            )
        if nb:
            edges.append(GraphEdge(edge_id=f"e-{i}", source=safe, target=nb, type=rel_name))

    return SearchResult(
        songs=[],
        nodes=nodes,
        edges=edges,
        total=len(nodes),
        query_time_ms=round((time.monotonic() - start) * 1000, 2),
    )


# ── 곡 상세 ─────────────────────────────────────────────────────────────────

async def get_song_detail(song_id: str) -> Optional[SongDetail]:
    """song_id (예: song_32183386) → 풀 메타+가사문장+감정분포."""
    sid = _short_id(song_id)
    if not sid.startswith("song_"):
        return None

    # 메타데이터
    meta_q = f"""{_PREFIXES}
SELECT ?title ?releasedDate ?lyrics ?artistNode ?artistName ?albumNode ?albumTitle ?coverUrl ?melonGenre ?composerLabel ?lyricistLabel ?genreLabel
WHERE {{
  msd:{sid} a ms:Song ;
            ms:title ?title .
  OPTIONAL {{ msd:{sid} ms:releasedDate ?releasedDate . }}
  OPTIONAL {{ msd:{sid} ms:lyrics ?lyrics . }}
  OPTIONAL {{ msd:{sid} ms:performedBy ?artistNode . ?artistNode ms:artistName ?artistName . }}
  OPTIONAL {{ msd:{sid} ms:inAlbum ?albumNode . ?albumNode ms:albumTitle ?albumTitle . }}
  OPTIONAL {{ msd:{sid} ms:albumCoverUrl ?coverUrl . }}
  OPTIONAL {{ msd:{sid} ms:melonGenre ?melonGenre . }}
  OPTIONAL {{ msd:{sid} ms:composedBy ?c . ?c rdfs:label ?composerLabel . FILTER(LANG(?composerLabel)="ko" || LANG(?composerLabel)="") }}
  OPTIONAL {{ msd:{sid} ms:wroteLyricsBy ?l . ?l rdfs:label ?lyricistLabel . FILTER(LANG(?lyricistLabel)="ko" || LANG(?lyricistLabel)="") }}
  OPTIONAL {{ msd:{sid} ms:hasGenre ?g . ?g rdfs:label ?genreLabel . FILTER(LANG(?genreLabel)="ko" || LANG(?genreLabel)="") }}
}}
"""
    # 가사 문장 + 감정
    sent_q = f"""{_PREFIXES}
SELECT ?ls ?text ?idx ?mood ?conf WHERE {{
  ?ls a ms:LyricSentence ;
      ms:partOf msd:{sid} ;
      rdfs:label ?text ;
      ms:sentenceIndex ?idx ;
      ms:hasMood ?mood .
  OPTIONAL {{ ?ls ms:taggingConfidence ?conf . }}
}} ORDER BY ?idx
"""
    try:
        meta_raw, sent_raw = await _execute_sparql(meta_q), await _execute_sparql(sent_q)
    except Exception:
        return None

    meta_b = meta_raw.get("results", {}).get("bindings", [])
    if not meta_b:
        return None

    title = _v(meta_b[0], "title") or sid
    year_v = _v(meta_b[0], "releasedDate")
    year_int = int(year_v[:4]) if year_v else None
    release_date_str = year_v if year_v else None
    artist = next((_v(b, "artistName") for b in meta_b if _v(b, "artistName")), None)
    artist_uri = next((_v(b, "artistNode") for b in meta_b if _v(b, "artistNode")), None)
    artist_id = _short_id(artist_uri) if artist_uri else None
    album = next((_v(b, "albumTitle") for b in meta_b if _v(b, "albumTitle")), None)
    album_uri = next((_v(b, "albumNode") for b in meta_b if _v(b, "albumNode")), None)
    album_id = _short_id(album_uri) if album_uri else None
    cover = _to_proxy_cover(next((_v(b, "coverUrl") for b in meta_b if _v(b, "coverUrl")), None))
    melon_g = next((_v(b, "melonGenre") for b in meta_b if _v(b, "melonGenre")), None)
    full_lyr = next((_v(b, "lyrics") for b in meta_b if _v(b, "lyrics")), None)
    composers = sorted({_v(b, "composerLabel") for b in meta_b if _v(b, "composerLabel")})
    lyricists = sorted({_v(b, "lyricistLabel") for b in meta_b if _v(b, "lyricistLabel")})
    genres = sorted({_v(b, "genreLabel") for b in meta_b if _v(b, "genreLabel")})
    if melon_g and melon_g not in genres:
        genres.append(melon_g)

    sentences: list[SentenceWithMood] = []
    counter: Counter = Counter()
    for b in sent_raw.get("results", {}).get("bindings", []):
        mood_ko = _mood_ko(_v(b, "mood")) or "기타"
        try:
            idx = int(_v(b, "idx") or 0)
            conf = float(_v(b, "conf") or 0.0)
        except (TypeError, ValueError):
            idx, conf = 0, 0.0
        sentences.append(
            SentenceWithMood(index=idx, text=_v(b, "text") or "", mood=mood_ko, confidence=conf)
        )
        counter[mood_ko] += 1

    total = sum(counter.values()) or 1
    mood_dist = MoodDistribution(
        counts=dict(counter),
        ratios={k: round(v / total, 4) for k, v in counter.items()},
        dominant=counter.most_common(1)[0][0] if counter else None,
    )

    return SongDetail(
        song_id=sid,
        title=title,
        artist=artist,
        year=year_int,
        release_date=release_date_str,
        album=album,
        album_id=album_id,
        artist_id=artist_id,
        cover_url=cover,
        composers=composers,
        lyricists=lyricists,
        genres=genres,
        full_lyrics=full_lyr,
        sentences=sentences,
        mood_distribution=mood_dist,
    )


# ── 검색 추론: 오타 교정 + 연관 검색어 ──────────────────────────────────────

_ALL_LABELS_CACHE: dict[str, list[tuple[str, str, str]]] = {}  # "labels" → [(label, type, uri)]


async def _all_labels() -> list[tuple[str, str, str]]:
    """모든 KG 라벨(곡·아티스트·장르·앨범·무드)을 캐시 (서버 수명 동안)."""
    if "labels" in _ALL_LABELS_CACHE:
        return _ALL_LABELS_CACHE["labels"]
    query = f"""{_PREFIXES}
SELECT DISTINCT ?node ?label ?type WHERE {{
  {{ ?node a ms:Song ; ms:title ?label . BIND("Song" AS ?type) }} UNION
  {{ ?node a ms:Artist ; ms:artistName ?label . BIND("Artist" AS ?type) }} UNION
  {{ ?node a ms:Album ; ms:albumTitle ?label . BIND("Album" AS ?type) }} UNION
  {{ ?node a ms:Genre ; rdfs:label ?label . FILTER(LANG(?label)="ko" || LANG(?label)="") . BIND("Genre" AS ?type) }} UNION
  {{ ?node a ms:Mood ; rdfs:label ?label . FILTER(LANG(?label)="ko" || LANG(?label)="") . BIND("Mood" AS ?type) }}
}}
"""
    try:
        raw = await _execute_sparql(query)
        items = [
            (_v(b, "label") or "", _v(b, "type") or "", _v(b, "node") or "")
            for b in raw.get("results", {}).get("bindings", [])
        ]
        _ALL_LABELS_CACHE["labels"] = [x for x in items if x[0]]
    except Exception:
        _ALL_LABELS_CACHE["labels"] = []
    return _ALL_LABELS_CACHE["labels"]


async def home_sections(per_section: int = 8) -> dict:
    """홈화면 5섹션 KG 데이터.
    - today: 무작위(곡 ID 모듈로) N
    - popular: 문장 수 많은 곡 N (대중성)
    - by_genre: 인기 3장르 × 각 N곡
    - by_era: 2019~2023 5연도 × 각 N곡
    - artists: 곡 수 많은 상위 8 아티스트
    """
    proxy = _to_proxy_cover

    # 모든 곡의 song-meta + genre + year + sentence_count + cover_url 한 번에 조회
    big_q = f"""{_PREFIXES}
SELECT ?song ?title ?artist ?releasedDate ?genre ?cover (COUNT(?ls) AS ?nsent) WHERE {{
  ?song a ms:Song ; ms:title ?title ; ms:performedBy ?a .
  ?a ms:artistName ?artist .
  OPTIONAL {{ ?song ms:releasedDate ?releasedDate . }}
  OPTIONAL {{ ?song ms:melonGenre ?genre . }}
  OPTIONAL {{ ?song ms:albumCoverUrl ?cover . }}
  OPTIONAL {{ ?ls ms:partOf ?song . }}
}} GROUP BY ?song ?title ?artist ?releasedDate ?genre ?cover
"""
    try:
        raw = await _execute_sparql(big_q)
        rows = raw.get("results", {}).get("bindings", [])
    except Exception:
        rows = []

    songs: list[dict] = []
    for b in rows:
        sid = _short_id(_v(b, "song") or "")
        if not sid:
            continue
        year_v = _v(b, "releasedDate")
        year_int = int(year_v[:4]) if year_v else None
        try:
            n = int(_v(b, "nsent") or 0)
        except (TypeError, ValueError):
            n = 0
        songs.append({
            "song_id": sid,
            "title": _v(b, "title") or "",
            "artist": _v(b, "artist"),
            "year": year_int,
            "genre": _v(b, "genre"),
            "cover_url": proxy(_v(b, "cover")),
            "sentence_count": n,
        })

    # ── 섹션별 분류 ─────────────────────────────────────
    from collections import Counter

    # 1) today — 무작위 셔플 시드 = song_id 모듈 안정
    import hashlib, time as _t
    today_seed = int(_t.time() // 86400)  # 하루 단위 안정
    today = sorted(songs, key=lambda s: hashlib.md5(f"{s['song_id']}{today_seed}".encode()).hexdigest())[:per_section]

    # 2) popular — sentence_count 많은 순
    popular = sorted(songs, key=lambda s: -s["sentence_count"])[:per_section]

    # 3) by_genre — 인기 3장르 × per_section
    genre_count = Counter(s["genre"] for s in songs if s["genre"])
    top_genres = [g for g, _ in genre_count.most_common(3)]
    by_genre = {
        g: [s for s in songs if s["genre"] == g][:per_section]
        for g in top_genres
    }

    # 4) by_era — 2019~2023 5연도
    by_era = {}
    for y in range(2019, 2024):
        by_era[str(y)] = [s for s in songs if s["year"] == y][:per_section]

    # 5) artists — 곡 수 많은 상위 8 아티스트 + 각 곡 1개 (대표)
    artist_songs: dict[str, list[dict]] = {}
    for s in songs:
        a = s["artist"] or "?"
        artist_songs.setdefault(a, []).append(s)
    top_artists = sorted(artist_songs.items(), key=lambda kv: -len(kv[1]))[:8]
    artists = [{"artist": a, "songs": arr[:per_section // 2]} for a, arr in top_artists]

    return {
        "today": today,
        "popular": popular,
        "by_genre": by_genre,
        "by_era": by_era,
        "artists": artists,
    }


async def popular_terms(limit_songs: int = 6) -> dict:
    """검색창 클릭 시 노출할 '인기 검색어'.
    - top_songs: 가사 문장 수 많은 상위 곡 제목 (데이터 풍부 = 사용자에게 보여주기 좋음)
    - moods: 6감정 라벨
    - artists: 곡 수 많은 상위 아티스트
    """
    q1 = f"""{_PREFIXES}
SELECT ?title (COUNT(?ls) AS ?n) WHERE {{
  ?song a ms:Song ; ms:title ?title .
  ?ls ms:partOf ?song .
}} GROUP BY ?title ORDER BY DESC(?n) LIMIT {int(limit_songs)}
"""
    q2 = f"""{_PREFIXES}
SELECT ?name (COUNT(?song) AS ?n) WHERE {{
  ?song a ms:Song ; ms:performedBy ?a .
  ?a ms:artistName ?name .
}} GROUP BY ?name ORDER BY DESC(?n) LIMIT 6
"""
    songs: list[str] = []
    artists: list[str] = []
    try:
        r1 = await _execute_sparql(q1)
        songs = [_v(b, "title") or "" for b in r1.get("results", {}).get("bindings", [])]
        r2 = await _execute_sparql(q2)
        artists = [_v(b, "name") or "" for b in r2.get("results", {}).get("bindings", [])]
    except Exception:
        pass
    return {
        "songs": [s for s in songs if s],
        "artists": [a for a in artists if a],
        "moods": ["기쁨", "슬픔", "분노", "불안", "상처", "당황"],
    }


async def suggest(query: str, k: int = 5) -> SuggestResult:
    """오타 교정 + 연관 검색어 제안.

    1. 정확/부분 매칭이 없으면 difflib.SequenceMatcher로 가장 가까운 라벨 추천 (오타 교정).
    2. 정확 매칭이 있으면, KG 1-hop으로 같은 무드/장르/아티스트 곡을 연관어로 반환.
    """
    labels = await _all_labels()
    q = query.strip()
    if not q:
        return SuggestResult(query=query)

    # 1. 정확/부분 매칭
    q_low = q.lower()
    exact = [(lbl, t, uri) for lbl, t, uri in labels if lbl.lower() == q_low]
    contains = [(lbl, t, uri) for lbl, t, uri in labels if q_low in lbl.lower()]

    corrected: Optional[str] = None
    candidates: list[str] = []

    if not exact and not contains:
        # 2. 오타 추정: difflib로 상위 k 후보
        all_labels_only = [lbl for lbl, _, _ in labels]
        ratios = sorted(
            ((difflib.SequenceMatcher(None, q_low, lbl.lower()).ratio(), lbl) for lbl in all_labels_only),
            reverse=True,
        )
        candidates = [lbl for r, lbl in ratios[:k] if r >= 0.45]
        corrected = candidates[0] if candidates else None
    else:
        # 부분 매칭 → 후보 제시
        candidates = [lbl for lbl, _, _ in (exact + contains)[:k]]

    # 3. 연관 검색어: 매칭된 첫 노드의 1-hop 무드·장르·아티스트
    related: list[str] = []
    target = exact[0] if exact else (contains[0] if contains else None)
    if target:
        _, _, uri = target
        rel_q = f"""{_PREFIXES}
SELECT DISTINCT ?label WHERE {{
  {{ <{uri}> ms:hasMood ?n . ?n rdfs:label ?label . FILTER(LANG(?label)="ko" || LANG(?label)="") }} UNION
  {{ <{uri}> ms:performedBy ?n . ?n ms:artistName ?label . }} UNION
  {{ <{uri}> ms:hasGenre ?n . ?n rdfs:label ?label . FILTER(LANG(?label)="ko" || LANG(?label)="") }} UNION
  {{ ?other ms:performedBy <{uri}> . ?other ms:title ?label . }}
}} LIMIT 8
"""
        try:
            raw = await _execute_sparql(rel_q)
            related = [_v(b, "label") or "" for b in raw.get("results", {}).get("bindings", [])]
            related = [r for r in related if r and r != q][:6]
        except Exception:
            related = []

    return SuggestResult(query=query, corrected=corrected, candidates=candidates, related=related)
