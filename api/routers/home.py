"""홈 화면 KG 기반 5섹션 추천."""
from fastapi import APIRouter, Depends, Query

from api.deps import get_current_user
from integration.kg.sparql_client import home_sections
from integration.cache import cache_result

router = APIRouter()


@router.get("/sections", summary="홈 5섹션 (오늘·인기·장르·시대·아티스트)")
@cache_result(ttl=300)
async def get_home_sections(
    per_section: int = Query(8, ge=3, le=16),
    current_user: dict = Depends(get_current_user),
) -> dict:
    return await home_sections(per_section=per_section)
