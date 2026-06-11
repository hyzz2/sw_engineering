"""
곡·아티스트·앨범·그래프 노드/엣지 Pydantic 스키마.
2nd Sprint UML 클래스 다이어그램(Song, Artist, Album, GraphNode, GraphEdge)을 기준으로 작성.
"""

from typing import Optional
from datetime import date
from uuid import UUID
from pydantic import BaseModel, Field


# ── 기본 엔티티 ────────────────────────────────────────────────────────────────

class Artist(BaseModel):
    """아티스트 정보."""

    artist_id: UUID = Field(..., description="아티스트 고유 UUID")
    name: str = Field(..., description="아티스트 이름")

    model_config = {"json_schema_extra": {"example": {"artist_id": "00000000-0000-0000-0000-000000000001", "name": "BTS"}}}


class Album(BaseModel):
    """앨범 정보."""

    album_id: UUID = Field(..., description="앨범 고유 UUID")
    name: str = Field(..., description="앨범명")

    model_config = {"json_schema_extra": {"example": {"album_id": "00000000-0000-0000-0000-000000000002", "name": "BE"}}}


class Genre(BaseModel):
    """장르 정보."""

    genre_id: UUID = Field(..., description="장르 고유 UUID")
    name: str = Field(..., description="장르명 (예: 발라드, 힙합)")


class Songwriter(BaseModel):
    """작곡가 정보."""

    songwriter_id: UUID = Field(..., description="작곡가 고유 UUID")
    name: str = Field(..., description="작곡가 이름")


class Lyricist(BaseModel):
    """작사가 정보."""

    lyricist_id: UUID = Field(..., description="작사가 고유 UUID")
    name: str = Field(..., description="작사가 이름")


# ── 곡 ────────────────────────────────────────────────────────────────────────

class Song(BaseModel):
    """곡 상세 정보 — KG의 Song 클래스에 대응."""

    song_id: UUID = Field(..., description="곡 고유 UUID")
    title: str = Field(..., description="곡 제목")
    year: Optional[int] = Field(None, ge=1900, le=2100, description="발매 연도")
    month: Optional[int] = Field(None, ge=1, le=12, description="발매 월")
    like_count: int = Field(0, ge=0, description="좋아요 수")
    lyric: Optional[str] = Field(None, description="가사 (일부 또는 전체)")
    released_date: Optional[date] = Field(None, description="발매일")

    # 관계 필드
    artists: list[Artist] = Field(default_factory=list, description="참여 아티스트 목록")
    album: Optional[Album] = Field(None, description="수록 앨범")
    genres: list[Genre] = Field(default_factory=list, description="장르 목록")
    songwriters: list[Songwriter] = Field(default_factory=list, description="작곡가 목록")
    lyricists: list[Lyricist] = Field(default_factory=list, description="작사가 목록")
    mood: Optional[str] = Field(None, description="감정/분위기 태그 (B 모델이 부여)")

    model_config = {
        "json_schema_extra": {
            "example": {
                "song_id": "00000000-0000-0000-0000-000000000010",
                "title": "봄날",
                "year": 2017,
                "month": 2,
                "like_count": 1500000,
                "lyric": "보고 싶다 이렇게 말하니까...",
                "released_date": "2017-02-13",
                "artists": [{"artist_id": "00000000-0000-0000-0000-000000000001", "name": "BTS"}],
                "album": {"album_id": "00000000-0000-0000-0000-000000000002", "name": "You Never Walk Alone"},
                "genres": [{"genre_id": "00000000-0000-0000-0000-000000000003", "name": "발라드"}],
                "songwriters": [],
                "lyricists": [],
                "mood": "슬픔",
            }
        }
    }


class SongCreate(BaseModel):
    """곡 등록 요청 스키마 (관리자 전용)."""

    title: str = Field(..., description="곡 제목")
    year: Optional[int] = Field(None, ge=1900, le=2100, description="발매 연도")
    month: Optional[int] = Field(None, ge=1, le=12, description="발매 월")
    lyric: Optional[str] = Field(None, description="가사")
    released_date: Optional[date] = Field(None, description="발매일")
    artist_ids: list[UUID] = Field(default_factory=list, description="참여 아티스트 UUID 목록")
    album_id: Optional[UUID] = Field(None, description="수록 앨범 UUID")
    genre_ids: list[UUID] = Field(default_factory=list, description="장르 UUID 목록")


# ── 그래프 ────────────────────────────────────────────────────────────────────

class GraphNode(BaseModel):
    """KG 그래프 노드 — C 프론트엔드 시각화에서 직접 사용."""

    node_id: str = Field(..., description="노드 식별자 (URI 또는 UUID 문자열)")
    label: str = Field(..., description="화면에 표시할 레이블")
    type: str = Field(..., description="노드 타입 (Song / Artist / Album / Genre / Mood 등)")
    properties: dict = Field(default_factory=dict, description="추가 속성 (연도, 좋아요 수 등)")

    model_config = {
        "json_schema_extra": {
            "example": {
                "node_id": "http://moodia.kr/song/001",
                "label": "봄날",
                "type": "Song",
                "properties": {"year": 2017, "like_count": 1500000},
            }
        }
    }


class GraphEdge(BaseModel):
    """KG 그래프 엣지 — C 프론트엔드 시각화에서 직접 사용."""

    edge_id: str = Field(..., description="엣지 식별자")
    source: str = Field(..., description="출발 노드 ID")
    target: str = Field(..., description="도착 노드 ID")
    type: str = Field(
        ...,
        description="관계 타입 (PERFORMED_BY / IN_ALBUM / HAS_GENRE / HAS_MOOD / SIMILAR_TO / INFLUENCED_BY 등)",
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "edge_id": "e-001",
                "source": "http://moodia.kr/song/001",
                "target": "http://moodia.kr/artist/001",
                "type": "PERFORMED_BY",
            }
        }
    }


# ── 플레이리스트 ──────────────────────────────────────────────────────────────

class PlaylistBase(BaseModel):
    """플레이리스트 공통 필드."""

    name: str = Field(..., min_length=1, max_length=100, description="플레이리스트 이름")
    description: Optional[str] = Field(None, max_length=500, description="설명")
    is_public: bool = Field(True, description="공개 여부")


class PlaylistCreate(PlaylistBase):
    """플레이리스트 생성 요청."""
    pass


class PlaylistUpdate(BaseModel):
    """플레이리스트 수정 요청 (부분 업데이트)."""

    name: Optional[str] = Field(None, min_length=1, max_length=100, description="새 이름")
    description: Optional[str] = Field(None, max_length=500, description="새 설명")
    is_public: Optional[bool] = Field(None, description="공개 여부 변경")


class Playlist(PlaylistBase):
    """플레이리스트 응답."""

    playlist_id: UUID = Field(..., description="플레이리스트 UUID")
    owner_id: UUID = Field(..., description="소유자 사용자 UUID")
    songs: list[Song] = Field(default_factory=list, description="수록된 곡 목록")


# ── 공통 응답 ─────────────────────────────────────────────────────────────────

class MessageResponse(BaseModel):
    """간단한 메시지 응답 (성공·삭제 등)."""

    message: str = Field(..., description="응답 메시지")


# ── KG-friendly 응답 (실데이터 string id) ───────────────────────────────────────

class SongSummary(BaseModel):
    """검색 결과·리스트용 곡 요약 — KG의 song_id(string) 기반."""

    song_id: str = Field(..., description="KG 노드 식별자 (예: song_32183386)")
    title: str = Field(..., description="곡 제목")
    artist: Optional[str] = Field(None, description="대표 아티스트")
    year: Optional[int] = Field(None, description="발매 연도")
    mood: Optional[str] = Field(None, description="대표 감정 (집계)")
    sentence_count: int = Field(0, description="가사 문장 수")
    cover_url: Optional[str] = Field(None, description="앨범 이미지 URL (큐레이션 시 추가)")
    matched_lyric: Optional[str] = Field(None, description="검색어가 매칭된 가사 한 줄 (snippet)")


class SentenceWithMood(BaseModel):
    """곡 가사 한 문장 + B 모델 감정 라벨."""

    index: int = Field(..., description="문장 순번")
    text: str = Field(..., description="문장 본문")
    mood: str = Field(..., description="감정 한국어 (분노/슬픔/불안/상처/당황/기쁨)")
    confidence: float = Field(..., description="라벨 신뢰도 0~1")


class MoodDistribution(BaseModel):
    """곡 전체 감정 분포 (6감정 비율)."""

    counts: dict[str, int] = Field(default_factory=dict, description="감정→문장 수")
    ratios: dict[str, float] = Field(default_factory=dict, description="감정→비율 (합=1)")
    dominant: Optional[str] = Field(None, description="우세 감정")


class SongDetail(BaseModel):
    """곡 상세 — 메타데이터 + 가사 + 문장별 감정 + 분포."""

    song_id: str = Field(..., description="KG 노드 식별자")
    title: str
    artist: Optional[str] = None
    year: Optional[int] = None
    release_date: Optional[str] = Field(None, description="정확한 발매일 (yyyy-mm-dd)")
    album: Optional[str] = None
    album_id: Optional[str] = Field(None, description="KG 앨범 노드 ID (album_<melonId>)")
    artist_id: Optional[str] = Field(None, description="KG 아티스트 노드 ID (artist_<slug>)")
    cover_url: Optional[str] = Field(None, description="앨범 이미지 URL")
    composers: list[str] = Field(default_factory=list)
    lyricists: list[str] = Field(default_factory=list)
    genres: list[str] = Field(default_factory=list)
    full_lyrics: Optional[str] = Field(None, description="가사 전문 (\\n 포함)")
    sentences: list[SentenceWithMood] = Field(default_factory=list, description="문장별 감정")
    mood_distribution: MoodDistribution = Field(default_factory=MoodDistribution)


class SuggestResult(BaseModel):
    """검색 추론 결과 — 오타 교정 + 연관 검색어."""

    query: str = Field(..., description="원 질의")
    corrected: Optional[str] = Field(None, description="가장 가까운 KG 라벨 (오타 교정 후보)")
    candidates: list[str] = Field(default_factory=list, description="유사 라벨 후보 (Levenshtein 정렬)")
    related: list[str] = Field(default_factory=list, description="KG 1-hop 연관 검색어")
