"""
발표자료용 KG 이미지 2종 생성.
  1) schema_ontology.png        — 온톨로지(T-Box) 클래스·관계 다이어그램
  2) kg_instance_love.png       — 실데이터 KG(A-Box) 서브그래프 "사랑인가 봐"
실행: conda run -n sw_eng python3 gen_kg_images.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib import font_manager as fm

# ── 한글 폰트 등록 ──────────────────────────────────────────────────────
FONT = "/usr/share/fonts/truetype/nanum/NanumGothic.ttf"
FONT_B = "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf"
fm.fontManager.addfont(FONT)
fm.fontManager.addfont(FONT_B)
plt.rcParams["font.family"] = "NanumGothic"
plt.rcParams["axes.unicode_minus"] = False
OUT = "/home/hj/research/sw_engineering/pm-agent/presentation/images"

# ── 색상 팔레트 ─────────────────────────────────────────────────────────
C_CORE = "#4F86C6"   # 핵심 엔티티 (Song/Artist/Album)
C_CLS  = "#E8913A"   # 분류 (Genre/Mood/Theme/Era)
C_NER  = "#9B6FB5"   # NER (Person/Agency/Place)
C_SENT = "#E86AA6"   # LyricSentence
C_SONG = "#2F5C94"   # Song 강조

# 흑백(MONO) 모드: True면 모든 노드 흰 배경·검은 테두리·검은 글자, 간선 검정
MONO = False


def box(ax, x, y, text, color, w=1.7, h=0.7, fs=12, bold=True, text_color="white"):
    if MONO:
        fc, ec, tc, lw = "white", "#000000", "#000000", 1.6
    else:
        fc, ec, tc, lw = color, "white", text_color, 1.5
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                 boxstyle="round,pad=0.06,rounding_size=0.12",
                 fc=fc, ec=ec, lw=lw, zorder=3))
    ax.text(x, y, text, ha="center", va="center", color=tc,
            fontsize=fs, fontweight="bold" if bold else "normal", zorder=4,
            fontproperties=fm.FontProperties(fname=FONT_B if bold else FONT, size=fs))


def edge(ax, p1, p2, label="", style="-", color="#555555", rad=0.0,
         lfs=10, lcolor="#333333", lbg="white"):
    if MONO:
        color = "#000000" if style == "-" else "#666666"
        lcolor = "#000000"
    arr = FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=14,
                          lw=1.4 if MONO else 1.6, color=color, ls=style,
                          connectionstyle=f"arc3,rad={rad}",
                          shrinkA=22, shrinkB=22, zorder=2)
    ax.add_patch(arr)
    if label:
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        mx += rad * (p2[1] - p1[1]) * 0.5
        my -= rad * (p2[0] - p1[0]) * 0.5
        ax.text(mx, my, label, ha="center", va="center", fontsize=lfs,
                color=lcolor, zorder=5,
                fontproperties=fm.FontProperties(fname=FONT, size=lfs),
                bbox=dict(boxstyle="round,pad=0.15", fc=lbg, ec="none", alpha=0.9))


def _suffix():
    return "_bw" if MONO else ""


# ════════════════════════════════════════════════════════════════════════
# 1) 온톨로지 스키마 (T-Box)
# ════════════════════════════════════════════════════════════════════════
def schema():
    fig, ax = plt.subplots(figsize=(14, 9.5))
    ax.set_xlim(0, 14); ax.set_ylim(0, 10.2); ax.axis("off")

    ax.text(7, 9.85, "Moodia 온톨로지 스키마 (OWL 2 + SKOS · v2.0.0)",
            ha="center", fontsize=18,
            fontproperties=fm.FontProperties(fname=FONT_B, size=18))
    ax.text(7, 9.4, "11 클래스 · 15 관계(ObjectProperty) · 17 데이터 속성",
            ha="center", fontsize=11, color="#666",
            fontproperties=fm.FontProperties(fname=FONT, size=11))

    pos = {
        "Song":        (7,   4.6),
        "Artist":      (3.2, 6.6),
        "Person":      (1.7, 4.6),
        "Agency":      (1.7, 8.0),
        "Album":       (3.6, 2.4),
        "Genre":       (6.4, 1.5),
        "Mood":        (10.8, 2.4),
        "LyricsTheme": (11.8, 5.0),
        "Era":         (10.8, 7.0),
        "Place":       (8.2, 7.8),
        "LyricSentence": (5.4, 8.4),
    }
    colors = {
        "Song": C_SONG, "Artist": C_CORE, "Album": C_CORE,
        "Genre": C_CLS, "Mood": C_CLS, "LyricsTheme": C_CLS, "Era": C_CLS,
        "Person": C_NER, "Agency": C_NER, "Place": C_NER,
        "LyricSentence": C_SENT,
    }
    labels = {
        "Song": "Song\n노래", "Artist": "Artist\n아티스트", "Album": "Album\n앨범",
        "Genre": "Genre\n장르", "Mood": "Mood\n분위기", "LyricsTheme": "LyricsTheme\n가사주제",
        "Era": "Era\n시대", "Person": "Person\n인물", "Agency": "Agency\n소속사",
        "Place": "Place\n장소", "LyricSentence": "LyricSentence\n가사문장",
    }

    # 관계
    edge(ax, pos["Song"], pos["Artist"], "performedBy", rad=0.0)
    edge(ax, pos["Song"], pos["Album"], "inAlbum", rad=0.0)
    edge(ax, pos["Song"], pos["Genre"], "hasGenre", rad=0.05)
    edge(ax, pos["Song"], pos["Mood"], "hasMood", rad=0.0)
    edge(ax, pos["Song"], pos["LyricsTheme"], "hasLyricsTheme", rad=0.05)
    edge(ax, pos["Song"], pos["Era"], "hasEra", rad=0.0)
    edge(ax, pos["Song"], pos["Place"], "mentionsPlace", rad=0.05)
    edge(ax, pos["Song"], pos["Person"], "composedBy", rad=-0.15)
    edge(ax, pos["Artist"], pos["Agency"], "signedWith", rad=0.0)
    edge(ax, pos["Artist"], pos["Person"], "subClassOf", style="--",
         color="#999", rad=0.0, lcolor="#888")
    edge(ax, pos["LyricSentence"], pos["Song"], "partOf", rad=0.0)
    # similarTo 대칭 (self-curve, 곡 아래쪽 빈 공간)
    sx, sy = pos["Song"]
    arr = FancyArrowPatch((sx - 0.45, sy - 0.42), (sx + 0.45, sy - 0.42),
                          arrowstyle="<|-|>", mutation_scale=11, lw=1.4,
                          color="#888", connectionstyle="arc3,rad=-1.2", zorder=2)
    ax.add_patch(arr)
    ax.text(sx, sy - 1.35, "similarTo (Symmetric)", fontsize=8.5, color="#888",
            ha="center", va="center", fontproperties=fm.FontProperties(fname=FONT, size=8.5))

    for k, (x, y) in pos.items():
        big = k in ("Song",)
        box(ax, x, y, labels[k], colors[k], w=2.0 if big else 1.75,
            h=0.85 if big else 0.72, fs=13 if big else 11)

    # 범례 (색상 모드에서만)
    if not MONO:
        leg = [(C_CORE, "핵심 엔티티"), (C_CLS, "분류(감정·장르·주제·시대)"),
               (C_NER, "NER 확장(인물·소속사·장소)"), (C_SENT, "가사문장(ML 자동태깅)")]
        for i, (c, t) in enumerate(leg):
            ax.add_patch(FancyBboxPatch((0.4, 0.5 + i * 0.5), 0.35, 0.32,
                         boxstyle="round,pad=0.02", fc=c, ec="none"))
            ax.text(0.9, 0.66 + i * 0.5, t, fontsize=10, va="center",
                    fontproperties=fm.FontProperties(fname=FONT, size=10))

    plt.tight_layout()
    fig.savefig(f"{OUT}/schema_ontology{_suffix()}.png", dpi=200,
                bbox_inches="tight", facecolor="white")
    print(f"saved schema_ontology{_suffix()}.png")


# ════════════════════════════════════════════════════════════════════════
# 2) 실데이터 KG 서브그래프 (A-Box) — "사랑인가 봐"
# ════════════════════════════════════════════════════════════════════════
def instance():
    fig, ax = plt.subplots(figsize=(14, 9.5))
    ax.set_xlim(0, 14); ax.set_ylim(0, 10); ax.axis("off")

    ax.text(7, 9.6, "구축된 지식그래프 — 실데이터 서브그래프 예시",
            ha="center", fontsize=18,
            fontproperties=fm.FontProperties(fname=FONT_B, size=18))
    ax.text(7, 9.15, "곡 '사랑인가 봐'(멜로망스, 2022) · 가사 24문장 감정 태깅 / 라이브 KG 128,836 트리플",
            ha="center", fontsize=10.5, color="#666",
            fontproperties=fm.FontProperties(fname=FONT, size=10.5))

    song = (7, 5.9)
    box(ax, *song, "사랑인가 봐\n(Song)", C_SONG, w=2.4, h=0.95, fs=13)

    # 곡-레벨 메타
    meta = {
        "멜로망스\n(Artist)":      ((3.0, 7.6), C_CORE, "performedBy"),
        "사랑인가 봐 OST\n(Album)": ((3.0, 4.3), C_CORE, "inAlbum"),
        "2020년대\n(Era)":         ((11.0, 7.6), C_CLS, "hasEra"),
        "기쁨\n(Mood·대표)":        ((11.0, 4.3), C_CLS, "hasMood"),
    }
    for txt, ((x, y), c, rel) in meta.items():
        box(ax, x, y, txt, c, w=2.1, h=0.78, fs=11)
        edge(ax, song, (x, y), rel, rad=0.0, lfs=9.5)

    # 문장-레벨 감정 태깅 (실제 가사 6문장 → mood)
    sents = [
        ("\"너와 함께 하고 싶은\n일들을\"", "기쁨", 0.99),
        ("\"아무래도 사랑인가 봐\"", "당황", 0.58),
        ("\"점점 너와 하고 싶은\n일들 생각하면서\"", "슬픔", 0.94),
        ("\"이건 누가 봐도\n사랑일 텐데\"", "기쁨", 0.99),
        ("\"종일 함께면 질릴 텐데\"", "불안", 0.51),
        ("\"나 돌아서도\n온통 너인 건\"", "기쁨", 0.86),
    ]
    mood_pos = {"기쁨": (3.0, 1.2), "당황": (5.6, 0.8), "슬픔": (8.4, 0.8), "불안": (11.0, 1.2)}
    mood_color = {"기쁨": "#E5B900", "당황": "#E8913A", "슬픔": "#4F86C6", "불안": "#9B6FB5"}
    for m, (x, y) in mood_pos.items():
        box(ax, x, y, m, mood_color[m], w=1.2, h=0.6, fs=11, text_color="white")

    sx0 = 1.4
    for i, (txt, mood, conf) in enumerate(sents):
        x = sx0 + i * 2.05
        y = 3.0
        box(ax, x, y, txt, C_SENT, w=1.85, h=0.95, fs=8.5)
        edge(ax, song, (x, y + 0.45), "partOf" if i == 0 else "", rad=0.0,
             color="#ccc", lfs=8)
        edge(ax, (x, y), mood_pos[mood], f"{conf:.2f}", rad=0.0,
             color=mood_color[mood], lfs=8, lcolor=mood_color[mood])

    ax.text(7, 2.0, "↑ 가사 문장(LyricSentence) → ms:hasMood → 감정 (신뢰도 = ms:taggingConfidence)",
            ha="center", fontsize=9.5, color="#999",
            fontproperties=fm.FontProperties(fname=FONT, size=9.5))

    # 분포 박스 (상단, 메타 노드 위)
    ax.text(7, 8.7,
            "문장 감정 분포: 기쁨 14 · 당황 4 · 불안 4 · 슬픔 2  →  대표(dominant) = 기쁨",
            ha="center", fontsize=10, color="#444",
            fontproperties=fm.FontProperties(fname=FONT, size=10),
            bbox=dict(boxstyle="round,pad=0.4", fc="#f3f3f3", ec="#ddd"))

    plt.tight_layout()
    fig.savefig(f"{OUT}/kg_instance_love{_suffix()}.png", dpi=200,
                bbox_inches="tight", facecolor="white")
    print(f"saved kg_instance_love{_suffix()}.png")


if __name__ == "__main__":
    for _mono in (False, True):
        MONO = _mono
        schema()
        instance()
    print("done")
