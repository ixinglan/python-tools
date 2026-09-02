"""密码安全：使用标准库做加盐哈希，不引入额外密码库。

思路：
  1. 每次注册/改密码都生成一个随机盐 salt；
  2. 用 PBKDF2 算法把「密码 + 盐」反复哈希 10 万次；
  3. 数据库只保存 算法$盐$哈希 这种格式的字符串。

即使数据库泄露，攻击者也很难从哈希反推出你的明文密码。
"""

import hashlib
import hmac
import secrets

_ITERATIONS = 100_000
_ALGORITHM = "pbkdf2_sha256"


def hash_password(password: str) -> str:
    """把明文密码变成不可逆的哈希字符串。"""
    salt = secrets.token_hex(16)  # 32 位十六进制随机盐
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        _ITERATIONS,
    ).hex()
    return f"{_ALGORITHM}${salt}${digest}"


def verify_password(password: str, stored: str) -> bool:
    """校验密码是否匹配。使用 hmac.compare_digest 防止计时攻击。"""
    try:
        algorithm, salt, expected = stored.split("$")
        if algorithm != _ALGORITHM:
            return False
        actual = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt),
            _ITERATIONS,
        ).hex()
        return hmac.compare_digest(actual, expected)
    except ValueError:
        return False
