"""
큐레이션 라우터 — 사용자가 직접 Melon 후보 중 곡을 선택하여 메타+앨범이미지를 저장한다.

GET  /admin/curate          — HTML 페이지 (곡 카드 그리드)
GET  /admin/candidates      — Melon 스크래퍼 결과 전체 JSON
GET  /admin/selected        — 현재 선택된 곡 JSON
POST /admin/select          — { csv_id, candidate } 저장 → curation/selected.json
"""

import json
from pathlib import Path

import httpx
from fastapi import APIRouter, Body, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse

from api.config import settings

router = APIRouter()


def _esc(s: str) -> str:
    return str(s or "").replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def _update_endpoint() -> str:
    """sparql_endpoint(query)에서 update endpoint 추론."""
    ep = settings.sparql_endpoint
    return ep.rsplit("/", 1)[0] + "/update" if ep.endswith("/sparql") else ep + "/update"


async def _patch_kg(csv_id: str, c: dict) -> dict:
    """선택 후보를 KG에 반영: Album 인스턴스 + Song→Album 링크 + cover_url."""
    csv_id = str(csv_id).strip()
    album_id = str(c.get("album_id") or "").strip()
    album = _esc(c.get("album") or "")
    cover = _esc(c.get("cover_url") or "")
    artist = _esc(c.get("artist") or "")
    genre = _esc(c.get("genre") or "")
    melon_song_id = _esc(c.get("song_id") or "")
    if not csv_id or not album_id:
        return {"patched": False, "reason": "missing csv_id or album_id"}

    # 기존 inAlbum/albumCoverUrl 제거 후 재삽입
    update = f"""
PREFIX ms:   <http://music-search.org/ontology#>
PREFIX msd:  <http://music-search.org/data/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

DELETE {{
  msd:song_{csv_id} ms:inAlbum ?old .
  msd:song_{csv_id} ms:albumCoverUrl ?cu .
  msd:song_{csv_id} ms:melonGenre ?g .
  msd:song_{csv_id} ms:melonSongId ?ms .
}}
WHERE {{
  OPTIONAL {{ msd:song_{csv_id} ms:inAlbum ?old }}
  OPTIONAL {{ msd:song_{csv_id} ms:albumCoverUrl ?cu }}
  OPTIONAL {{ msd:song_{csv_id} ms:melonGenre ?g }}
  OPTIONAL {{ msd:song_{csv_id} ms:melonSongId ?ms }}
}};

INSERT DATA {{
  msd:album_{album_id} a ms:Album ;
                       rdfs:label "{album}"@ko ;
                       ms:albumTitle "{album}" ;
                       ms:albumCoverUrl "{cover}" .
  msd:song_{csv_id} ms:inAlbum msd:album_{album_id} ;
                    ms:albumCoverUrl "{cover}" ;
                    ms:melonGenre "{genre}" ;
                    ms:melonSongId "{melon_song_id}" .
}}
"""
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.post(
                _update_endpoint(),
                content=update.encode("utf-8"),
                headers={"Content-Type": "application/sparql-update"},
            )
        return {"patched": r.status_code in (200, 204), "status": r.status_code}
    except Exception as e:
        return {"patched": False, "reason": str(e)}

_CANDIDATES = Path("/home/hj/research/sw_engineering/B_ml-kg-support-agent/data_expansion/v3/melon_candidates.json")
_SELECTED = Path("/home/hj/research/sw_engineering/D_backend-agent/curation/selected.json")
_SELECTED.parent.mkdir(parents=True, exist_ok=True)


def _load_candidates() -> dict:
    if not _CANDIDATES.exists():
        return {}
    try:
        return json.loads(_CANDIDATES.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _load_selected() -> dict:
    if not _SELECTED.exists():
        return {}
    try:
        return json.loads(_SELECTED.read_text(encoding="utf-8"))
    except Exception:
        return {}


@router.get("/candidates", include_in_schema=False)
async def list_candidates() -> JSONResponse:
    """원본 og:image URL을 그대로 반환. HTML에서 /v1/cover?u=...로 wrap."""
    return JSONResponse(_load_candidates(), headers={"Cache-Control": "no-store"})


@router.get("/selected", include_in_schema=False)
async def list_selected() -> JSONResponse:
    return JSONResponse(_load_selected())


@router.post("/select", include_in_schema=False)
async def save_selection(body: dict = Body(...)) -> JSONResponse:
    csv_id = str(body.get("csv_id") or "").strip()
    cand = body.get("candidate") or {}
    if not csv_id or not cand:
        raise HTTPException(400, "csv_id and candidate required")
    selected = _load_selected()
    selected[csv_id] = cand
    _SELECTED.write_text(json.dumps(selected, ensure_ascii=False, indent=2), encoding="utf-8")
    kg = await _patch_kg(csv_id, cand)
    return JSONResponse({"ok": True, "total_selected": len(selected), "kg": kg})


@router.delete("/select/{csv_id}", include_in_schema=False)
async def remove_selection(csv_id: str) -> JSONResponse:
    selected = _load_selected()
    if csv_id in selected:
        del selected[csv_id]
        _SELECTED.write_text(json.dumps(selected, ensure_ascii=False, indent=2), encoding="utf-8")
    return JSONResponse({"ok": True, "total_selected": len(selected)})


@router.get("/curate", response_class=HTMLResponse, include_in_schema=False)
async def curate_page() -> HTMLResponse:
    return HTMLResponse(_CURATE_HTML)


_CURATE_HTML = r"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="UTF-8" />
<title>Moodia · Melon 큐레이션</title>
<meta name="viewport" content="width=device-width, initial-scale=1" />
<style>
:root { --pink:#F72798; --orange:#F57D1F; --yellow:#EBF400; --bg:#fff; --fg:#222; --card:#f7f7f9; --muted:#888; --border:#eaeaea; }
@media (prefers-color-scheme: dark) {
  :root { --bg:#0e0e10; --fg:#eee; --card:#1c1c20; --muted:#aaa; --border:#2a2a30; }
}
* { box-sizing:border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, 'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif; background:var(--bg); color:var(--fg); margin:0; padding:0; }
header { background: linear-gradient(135deg, var(--pink), var(--orange) 50%, var(--yellow)); color:#fff; padding:20px 24px; position:sticky; top:0; z-index:10; }
header h1 { margin:0; font-size:20px; }
header .stats { font-size:13px; opacity:.95; margin-top:4px; }
.controls { display:flex; gap:8px; flex-wrap:wrap; padding:14px 24px; background:var(--card); border-bottom:1px solid var(--border); position:sticky; top:64px; z-index:9; }
.controls input { flex:1; min-width:200px; padding:8px 12px; border-radius:8px; border:1px solid var(--border); background:var(--bg); color:var(--fg); }
.controls button { padding:8px 14px; border-radius:8px; border:1px solid var(--border); background:var(--bg); color:var(--fg); cursor:pointer; }
.controls button.active { background:var(--pink); color:#fff; border-color:var(--pink); }
.list { padding:16px 24px; }
.song-row { background:var(--card); border:1px solid var(--border); border-radius:14px; padding:14px; margin-bottom:14px; }
.song-row .head { display:flex; justify-content:space-between; align-items:baseline; margin-bottom:10px; flex-wrap:wrap; gap:6px; }
.song-row .csv { font-weight:700; font-size:15px; }
.song-row .csv small { color:var(--muted); font-weight:400; margin-left:8px; }
.song-row .badge { font-size:11px; padding:2px 8px; border-radius:6px; background:#eaeaea; color:#444; }
.song-row .badge.selected { background:var(--pink); color:#fff; }
.cands { display:grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap:10px; }
.cand { background:var(--bg); border:2px solid var(--border); border-radius:12px; padding:8px; cursor:pointer; transition: all .15s; display:flex; flex-direction:column; gap:4px; }
.cand:hover { border-color:var(--orange); transform: translateY(-2px); }
.cand.chosen { border-color:var(--pink); background: linear-gradient(135deg, rgba(247,39,152,.06), rgba(245,125,31,.06)); }
.cand img { width:100%; aspect-ratio:1; object-fit:cover; border-radius:8px; background:#222; }
.cand .ttl { font-weight:600; font-size:13px; line-height:1.3; max-height:34px; overflow:hidden; text-overflow:ellipsis; }
.cand .meta { font-size:11px; color:var(--muted); }
.empty { text-align:center; padding:60px 20px; color:var(--muted); }
.no-image { display:flex; align-items:center; justify-content:center; color:var(--muted); font-size:11px; }
</style></head>
<body>
<header>
  <h1>🎵 Moodia · Melon 큐레이션</h1>
  <div class="stats" id="stats">불러오는 중…</div>
</header>
<div class="controls">
  <input id="filter" placeholder="제목·아티스트로 필터" />
  <button data-mode="all" class="active">전체</button>
  <button data-mode="pending">미선택만</button>
  <button data-mode="selected">선택됨</button>
</div>
<div class="list" id="list"></div>

<script>
let CANDS = {};
let SELECTED = {};
let mode = 'all';
let filter = '';

async function loadAll() {
  const [cR, sR] = await Promise.all([fetch('/admin/candidates'), fetch('/admin/selected')]);
  CANDS = await cR.json();
  SELECTED = await sR.json();
  render();
}

function render() {
  const list = document.getElementById('list');
  const ids = Object.keys(CANDS);
  const fl = filter.toLowerCase();
  const visible = ids.filter(id => {
    const e = CANDS[id];
    if (mode === 'pending' && SELECTED[id]) return false;
    if (mode === 'selected' && !SELECTED[id]) return false;
    if (fl && !(e.csv_title.toLowerCase().includes(fl) || e.csv_artist.toLowerCase().includes(fl))) return false;
    return true;
  });
  document.getElementById('stats').textContent =
    `전체 ${ids.length}곡 · 선택 ${Object.keys(SELECTED).length}곡 · 표시 ${visible.length}곡`;
  list.innerHTML = visible.map(id => {
    const e = CANDS[id];
    const cur = SELECTED[id];
    const pickedSong = cur ? cur.song_id : null;
    return `<div class="song-row" data-id="${id}">
      <div class="head">
        <div class="csv">${esc(e.csv_title)} <small>by ${esc(e.csv_artist)} (${e.year})</small></div>
        <div class="badge ${cur ? 'selected' : ''}">${cur ? '✓ 선택됨: ' + esc(cur.album || '') : '미선택'}</div>
      </div>
      <div class="cands">
        ${e.candidates.map(c => `
          <div class="cand ${c.song_id === pickedSong ? 'chosen' : ''}" data-csv="${id}" data-song="${c.song_id}">
            <img src="${c.cover_url ? '/v1/cover?u=' + encodeURIComponent(c.cover_url) : ''}" loading="lazy" onerror="this.style.display='none';this.nextElementSibling.style.display='flex'" />
            <div class="no-image" style="display:none;height:100px">no image</div>
            <div class="ttl">${esc(c.title)}</div>
            <div class="meta">${esc(c.artist || '?')}<br/>${esc(c.album || '?')} · ${esc(c.year || '?')} · ${esc(c.genre || '?')}</div>
          </div>`).join('') || '<div class="empty">후보 없음</div>'}
      </div>
    </div>`;
  }).join('') || '<div class="empty">표시할 항목 없음</div>';

  list.querySelectorAll('.cand').forEach(el => {
    el.addEventListener('click', async () => {
      const csvId = el.dataset.csv;
      const songId = el.dataset.song;
      const cand = CANDS[csvId].candidates.find(c => c.song_id === songId);
      const r = await fetch('/admin/select', {
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body: JSON.stringify({csv_id: csvId, candidate: cand}),
      });
      if (r.ok) {
        SELECTED[csvId] = cand;
        render();
      }
    });
  });
}

function esc(s) {
  return String(s||'').replace(/[&<>"']/g, ch =>
    ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch])
  );
}

document.getElementById('filter').addEventListener('input', e => { filter = e.target.value; render(); });
document.querySelectorAll('.controls button[data-mode]').forEach(b => {
  b.addEventListener('click', () => {
    document.querySelectorAll('.controls button[data-mode]').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    mode = b.dataset.mode;
    render();
  });
});
loadAll();
setInterval(loadAll, 30000);  // Melon 스크래핑 진행 시 후보 자동 갱신
</script>
</body></html>"""
