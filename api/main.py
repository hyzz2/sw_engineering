"""
Moodia FastAPI 애플리케이션 엔트리포인트.

실행:
    uvicorn api.main:app --reload
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse, Response
from fastapi.staticfiles import StaticFiles

from api.config import settings
from api.routers import auth, search, autocomplete, explore, songs, playlists, favorites, suggest, popular, admin_curate, cover, home, me, social, extras, album_artist

# Flutter Web build 위치 (C 에이전트 산출물)
_WEB_DIR = Path("/home/hj/research/sw_engineering/C_frontend-agent/moodia_app/build/web")

from auth.user_db import init_db as _init_user_db
_init_user_db()

app = FastAPI(
    title="Moodia API",
    description="지식그래프 기반 노래 검색·감정 분석 백엔드 (D_backend-agent)",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# ── CORS 미들웨어 ──────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── 라우터 등록 (/v1 prefix) ───────────────────────────────────────────────────
_V1 = "/v1"

app.include_router(auth.router,         prefix=f"{_V1}/auth",         tags=["인증"])
app.include_router(search.router,       prefix=f"{_V1}/search",       tags=["검색"])
app.include_router(autocomplete.router, prefix=f"{_V1}/autocomplete", tags=["자동완성"])
app.include_router(suggest.router,      prefix=f"{_V1}/suggest",      tags=["검색 추론"])
app.include_router(popular.router,      prefix=f"{_V1}/popular",      tags=["인기 검색어"])
app.include_router(home.router,         prefix=f"{_V1}/home",         tags=["홈 섹션"])
app.include_router(me.router,           prefix=f"{_V1}/me",           tags=["내 정보"])
app.include_router(social.router,       prefix=f"{_V1}",              tags=["소셜 (팔로우/스토리)"])
app.include_router(extras.router,       prefix=f"{_V1}",              tags=["추가 기능 (알림/통계/챌린지/협업)"])
app.include_router(album_artist.router, prefix=f"{_V1}",              tags=["앨범·아티스트 페이지 (KG)"])
app.include_router(cover.router,        prefix=f"{_V1}/cover",        tags=["앨범 이미지 프록시"])
app.include_router(admin_curate.router, prefix="/admin",              tags=["큐레이션"])
app.include_router(explore.router,      prefix=f"{_V1}/explore",      tags=["그래프 탐색"])
app.include_router(songs.router,        prefix=f"{_V1}/songs",        tags=["곡"])
app.include_router(playlists.router,    prefix=f"{_V1}/playlists",    tags=["플레이리스트"])
app.include_router(favorites.router,    prefix=f"{_V1}/favorites",    tags=["즐겨찾기"])


# ── 헬스체크 ──────────────────────────────────────────────────────────────────
@app.get("/healthz", tags=["운영"], summary="헬스체크")
async def health_check() -> JSONResponse:
    """
    서비스 가용성 확인 엔드포인트.
    로드밸런서·모니터링 시스템이 주기적으로 호출한다.
    """
    return JSONResponse(content={"status": "ok", "version": "1.0.0"})


# ── API 루트 정보 (정적 파일과 충돌 회피용 별도 경로) ─────────────────────
@app.get("/api", tags=["운영"], summary="API 정보")
async def api_info() -> JSONResponse:
    """API 루트 — 문서 URL 안내."""
    return JSONResponse(
        content={
            "message": "Moodia API v1",
            "docs": "/docs",
            "health": "/healthz",
        }
    )


# ── Flutter Web 정적 파일 서빙 (마지막에 마운트해 API 라우트 우선) ─────────
# 같은 origin에서 정적 + API를 모두 제공 → CORS 불필요
if _WEB_DIR.exists() and (_WEB_DIR / "index.html").exists():
    # SPA fallback: 알 수 없는 경로는 index.html 반환 (go_router 클라이언트 라우팅 지원)
    app.mount("/_static", StaticFiles(directory=str(_WEB_DIR)), name="static")

    # API/시스템 경로는 SPA fallback에서 제외
    _SKIP_PREFIXES = ("v1/", "v1", "healthz", "docs", "redoc", "openapi.json", "api", "_static", "admin/", "admin", "cover/", "cover")

    # 캐시 무효화 헤더 (service worker가 옛 자산을 잡지 않도록)
    _NO_CACHE = {
        "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
        "Pragma": "no-cache",
    }

    @app.get("/{full_path:path}", include_in_schema=False)
    async def spa_fallback(full_path: str):
        if any(full_path.startswith(p) for p in _SKIP_PREFIXES):
            from fastapi import HTTPException
            raise HTTPException(status_code=404, detail="Not Found")
        # 옛 service worker 강제 무효화: flutter_service_worker.js에 Clear-Site-Data
        if full_path == "flutter_service_worker.js":
            return Response(
                content="self.addEventListener('install',e=>self.skipWaiting());"
                        "self.addEventListener('activate',e=>{caches.keys().then(ks=>ks.forEach(k=>caches.delete(k)));self.clients.claim();});",
                media_type="application/javascript",
                headers={**_NO_CACHE, "Clear-Site-Data": '"cache", "storage"'},
            )
        target = _WEB_DIR / full_path
        if target.is_file():
            return FileResponse(target, headers=_NO_CACHE)
        return FileResponse(_WEB_DIR / "index.html", headers=_NO_CACHE)
