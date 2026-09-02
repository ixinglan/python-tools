"""端到端页面测试：注册、登录、数据隔离、打卡、补卡。"""

from sqlmodel import Session, SQLModel, create_engine
from starlette.testclient import TestClient

from app.main import app
from app.routers import pages


def make_client(tmp_path):
    """使用临时数据库 + 依赖覆盖，避免测试污染真实数据。"""
    engine = create_engine(f"sqlite:///{tmp_path}/test.db")
    SQLModel.metadata.create_all(engine)

    def override_get_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[pages.get_session] = override_get_session
    return TestClient(app)


def register_and_login(client: TestClient, username: str, password: str = "secret123"):
    """注册一个用户并自动登录（页面表单流程）。"""
    response = client.post(
        "/register",
        data={"username": username, "password": password, "display_name": username},
        follow_redirects=False,
    )
    assert response.status_code == 303


def create_habit(client: TestClient, name: str) -> int:
    """创建习惯并返回 habit_id。"""
    response = client.post("/habits", data={"name": name, "description": ""}, follow_redirects=False)
    assert response.status_code == 303
    # 重定向到 / 说明创建成功；这里用列表页验证一下
    home = client.get("/")
    assert name in home.text
    return 1  # 临时数据库第一条记录 id 为 1


def test_home_requires_login(tmp_path):
    client = make_client(tmp_path)
    home = client.get("/")
    assert "登录" in home.text
    app.dependency_overrides.clear()


def test_register_login_and_habit_flow(tmp_path):
    client = make_client(tmp_path)
    register_and_login(client, "alice")
    create_habit(client, "阅读")

    # 打卡一次后，详情页走势数据里应出现 1
    response = client.post("/habits/1/toggle", follow_redirects=False)
    assert response.status_code == 303
    data = client.get("/habits/1/chart-data").json()
    assert any(value == 1 for value in data["values"])

    # 补卡接口可以给最近日期补卡
    from datetime import date, timedelta

    yesterday = (date.today() - timedelta(days=1)).isoformat()
    response = client.post("/habits/1/checkin", data={"check_date": yesterday}, follow_redirects=False)
    assert response.status_code == 303
    app.dependency_overrides.clear()


def test_user_data_isolation(tmp_path):
    client = make_client(tmp_path)
    register_and_login(client, "alice")
    create_habit(client, "Alice 的秘密习惯")

    # alice 退出，bob 注册登录
    client.post("/logout", follow_redirects=False)
    register_and_login(client, "bob")
    home = client.get("/")
    assert "Alice 的秘密习惯" not in home.text
    app.dependency_overrides.clear()


def test_duplicate_username_rejected(tmp_path):
    client = make_client(tmp_path)
    register_and_login(client, "dupe")
    client.post("/logout", follow_redirects=False)
    response = client.post(
        "/register",
        data={"username": "dupe", "password": "secret123", "display_name": "x"},
        follow_redirects=True,
    )
    assert "用户名已存在" in response.text
    app.dependency_overrides.clear()
