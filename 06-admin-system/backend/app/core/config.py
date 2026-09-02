"""应用配置：从 .env 或环境变量读取。"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """全局配置。

    pydantic-settings 会自动读取 .env 文件；
    字段名和 .env 里的键一一对应（不区分大小写）。
    """

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "sqlite:///./data/admin.db"
    # 生产环境必须换成随机长字符串，JWT 就是靠它签名防伪的
    # 默认值只用于本地开发；生产环境必须通过环境变量换成 32 字节以上的随机串
    secret_key: str = "please-change-me-to-a-long-random-secret-0123456789"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24
    # 前端开发服务器的地址，多个地址用逗号分隔
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    # 日志级别
    log_level: str = "INFO"
    # 可选 Redis 缓存地址；留空则使用进程内缓存（适合学习/单机）
    redis_url: str = ""

    @property
    def cors_origin_list(self) -> list[str]:
        """把逗号分隔的字符串转成列表，供 CORS 中间件使用。"""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


# 模块级单例：整个应用共享同一个配置对象
settings = Settings()
