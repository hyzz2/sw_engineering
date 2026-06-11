"""
로그인 실패 잠금 모듈 (Redis 카운터 기반).

정책:
- 5회 연속 로그인 실패 → 10분 잠금
- 성공 로그인 시 카운터 초기화
- Redis key: "lockout:{email}"  (TTL = 잠금 지속 시간)
- Redis key: "failures:{email}" (TTL = 잠금 지속 시간)

현재는 Redis 연결 없이 동작하는 placeholder 구현.
3차 스프린트에서 redis.asyncio 로 교체 예정.
"""

from api.config import settings

# placeholder: 실제 Redis 클라이언트로 교체 예정
# import redis.asyncio as aioredis
# _redis = aioredis.from_url(settings.redis_url)

_FAILURE_KEY_PREFIX = "failures:"
_LOCKOUT_KEY_PREFIX = "lockout:"


async def check_lockout(email: str) -> bool:
    """
    해당 이메일이 현재 잠금 상태인지 확인한다.

    Args:
        email: 로그인 시도 이메일

    Returns:
        bool: 잠금 상태이면 True, 아니면 False
    """
    # TODO(3차 스프린트): Redis에서 lockout:{email} 키 존재 여부 확인
    # locked = await _redis.exists(f"{_LOCKOUT_KEY_PREFIX}{email}")
    # return bool(locked)
    return False  # placeholder


async def record_failure(email: str) -> int:
    """
    로그인 실패를 기록하고 현재 실패 횟수를 반환한다.
    실패 횟수가 설정값(기본 5회) 이상이면 잠금 키를 설정한다.

    Args:
        email: 로그인 시도 이메일

    Returns:
        int: 현재 누적 실패 횟수
    """
    # TODO(3차 스프린트):
    # count = await _redis.incr(f"{_FAILURE_KEY_PREFIX}{email}")
    # await _redis.expire(f"{_FAILURE_KEY_PREFIX}{email}", settings.login_lockout_seconds)
    # if count >= settings.login_max_attempts:
    #     await _redis.setex(f"{_LOCKOUT_KEY_PREFIX}{email}", settings.login_lockout_seconds, 1)
    # return count
    return 1  # placeholder


async def reset_lockout(email: str) -> None:
    """
    로그인 성공 시 실패 카운터와 잠금 키를 초기화한다.

    Args:
        email: 로그인 성공한 이메일
    """
    # TODO(3차 스프린트):
    # await _redis.delete(f"{_FAILURE_KEY_PREFIX}{email}")
    # await _redis.delete(f"{_LOCKOUT_KEY_PREFIX}{email}")
    pass  # placeholder
