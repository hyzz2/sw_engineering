"""
비밀번호 해시 모듈.

bcrypt cost 12 이상 단방향 암호화.
passlib 라이브러리를 사용해 hash_password / verify_password 를 제공한다.
평문 비밀번호는 절대 저장하지 않는다.
"""

from passlib.context import CryptContext

# bcrypt cost 12 — Product Backlog 비기능 요구사항
_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)


def hash_password(plain_password: str) -> str:
    """
    평문 비밀번호를 bcrypt (cost 12)로 해시하여 반환한다.

    Args:
        plain_password: 사용자가 입력한 평문 비밀번호

    Returns:
        str: bcrypt 해시 문자열 (DB 저장용)
    """
    return _pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    평문 비밀번호와 저장된 bcrypt 해시를 비교한다.

    Args:
        plain_password: 로그인 시 입력한 평문 비밀번호
        hashed_password: DB에 저장된 bcrypt 해시

    Returns:
        bool: 일치하면 True, 불일치하면 False
    """
    return _pwd_context.verify(plain_password, hashed_password)
