"""管理后台后端包。

采用当前主流的"分层架构"：
  core      配置与安全（密钥、密码哈希、JWT）
  db        数据库连接与初始化
  models    ORM 数据模型（表结构）
  schemas   Pydantic 数据校验（接口的输入/输出格式）
  api       路由层（HTTP 入口）
  utils     通用工具

请求的流动方向是：
  浏览器请求 -> api 路由 -> models 查询 -> 数据库
               |                |
               +-- schemas 校验数据
"""

__version__ = "0.1.0"
