"""密码安全函数测试。"""

from app.services.security import hash_password, verify_password


def test_password_round_trip():
    hashed = hash_password("secret123")
    assert hashed != "secret123"
    assert verify_password("secret123", hashed)
    assert not verify_password("wrong", hashed)


def test_same_password_different_hash():
    assert hash_password("same") != hash_password("same")


def test_corrupt_hash_rejected():
    assert not verify_password("anything", "not-a-valid-format")
