"""安全模块测试：密码哈希与 JWT。"""

import pytest
from fastapi import HTTPException

from app.core.security import (
    create_access_token,
    decode_access_token,
    get_current_user,
    hash_password,
    verify_password,
)


def test_password_hash_round_trip():
    hashed = hash_password("my-password")
    assert hashed != "my-password"
    assert verify_password("my-password", hashed)
    assert not verify_password("wrong", hashed)


def test_same_password_different_hash():
    # bcrypt 每次生成随机盐，所以相同密码的哈希也应不同
    assert hash_password("same") != hash_password("same")


def test_token_round_trip():
    token = create_access_token(subject="42")
    payload = decode_access_token(token)
    assert payload is not None
    assert payload["sub"] == "42"


def test_invalid_token_returns_none():
    assert decode_access_token("not-a-token") is None


def test_get_current_user_requires_token():
    with pytest.raises(HTTPException):
        get_current_user(credentials=None)
