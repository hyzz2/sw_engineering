"""
Redis 캐시 데코레이터 모듈.

@cache_result(ttl=300) 데코레이터를 라우터 함수에 적용하면
함수 인자를 키로 하는 Redis 캐시를 자동으로 적용한다.

현재는 Redis 연결 없이 동작하는 pass-through placeholder 구현.
3차 스프린트에서 redis.asyncio 로 교체 예정.
"""

import functools
import json
import hashlib
from typing import Any, Callable

# TODO(3차 스프린트): Redis 클라이언트 초기화
# import redis.asyncio as aioredis
# from api.config import settings
# _redis = aioredis.from_url(settings.redis_url, decode_responses=True)


def cache_result(ttl: int = 300):
    """
    비동기 함수의 결과를 Redis에 캐싱하는 데코레이터.

    캐시 키: SHA256(함수명 + 인자 JSON)
    TTL: 기본 300초 (5분)

    Args:
        ttl: 캐시 유지 시간(초). 기본 300초 (Product Backlog TTL 5분 요구사항).

    Usage:
        @router.get("/search")
        @cache_result(ttl=300)
        async def search(...): ...
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            # ── 캐시 키 생성 ────────────────────────────────────────────────
            cache_payload = {
                "fn": func.__name__,
                "args": str(args),
                "kwargs": {k: str(v) for k, v in kwargs.items()},
            }
            cache_key = "cache:" + hashlib.sha256(
                json.dumps(cache_payload, sort_keys=True).encode()
            ).hexdigest()

            # TODO(3차 스프린트): Redis에서 캐시 조회
            # cached = await _redis.get(cache_key)
            # if cached:
            #     return json.loads(cached)

            result = await func(*args, **kwargs)

            # TODO(3차 스프린트): 결과를 Redis에 저장
            # await _redis.setex(cache_key, ttl, json.dumps(result, default=str))

            return result

        return wrapper
    return decorator
