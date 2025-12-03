"""API接口单元测试"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from cashlog.models.db import Base, get_db
from cashlog.api import create_app
from cashlog.services.todo_service import TodoService
from cashlog.services.transaction_service import TransactionService

# 使用内存数据库进行测试
TEST_DATABASE_URL = "sqlite:///:memory:"

@pytest.fixture(scope="module")
def test_db():
    """创建测试数据库会话"""
    engine = create_engine(TEST_DATABASE_URL, echo=False)
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="module")
def client(test_db):
    """创建FastAPI测试客户端"""
    app = create_app()
    
    def override_get_db():
        try:
            yield test_db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

@pytest.fixture(scope="module")
def sample_todos(test_db):
    """创建测试待办事项数据"""
    todo_data1 = {
        "content": "完成项目报告",
        "category": "工作",
        "tags": "重要,紧急",
        "deadline": "2024-12-31 18:00:00"
    }
    todo_data2 = {
        "content": "学习Python新特性",
        "category": "学习",
        "tags": "自我提升"
    }
    todo_data3 = {
        "content": "购买生活用品",
        "category": "生活",
        "tags": "日常"
    }
    
    todo1 = TodoService.create_todo(test_db, todo_data1)
    todo2 = TodoService.create_todo(test_db, todo_data2)
    todo3 = TodoService.create_todo(test_db, todo_data3)
    
    return [todo1, todo2, todo3]

@pytest.fixture(scope="module")
def sample_transactions(test_db):
    """创建测试交易记录数据"""
    transaction_data1 = {
        "amount": "5000.00",
        "category": "工资",
        "tags": "收入,月度",
        "notes": "12月份工资"
    }
    transaction_data2 = {
        "amount": "-150.00",
        "category": "餐饮",
        "tags": "支出,午餐",
        "notes": "工作日午餐"
    }
    transaction_data3 = {
        "amount": "-100.00",
        "category": "交通",
        "tags": "支出,地铁"
    }
    
    transaction1 = TransactionService.create_transaction(test_db, transaction_data1)
    transaction2 = TransactionService.create_transaction(test_db, transaction_data2)
    transaction3 = TransactionService.create_transaction(test_db, transaction_data3)
    
    return [transaction1, transaction2, transaction3]

class TestTodoAPI:
    """待办事项API测试"""
    
    def test_get_todos_success(self, client, sample_todos):
        """测试成功查询待办事项列表"""
        response = client.get("/api/v1/todos")
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert data["msg"] == "查询成功"
        assert len(data["data"]["items"]) == 3
        assert data["data"]["pagination"]["total"] == 3
        assert data["data"]["pagination"]["page"] == 1
        assert data["data"]["pagination"]["size"] == 20
    
    def test_get_todos_pagination(self, client, sample_todos):
        """测试待办事项列表分页查询"""
        response = client.get("/api/v1/todos?page=1&size=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]["items"]) == 2
        assert data["data"]["pagination"]["total"] == 3
        assert data["data"]["pagination"]["total_pages"] == 2
    
    def test_get_todos_by_status(self, client, sample_todos):
        """测试按状态查询待办事项"""
        response = client.get("/api/v1/todos?status=todo")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]["items"]) == 3
    
    def test_get_todos_by_category(self, client, sample_todos):
        """测试按分类查询待办事项"""
        response = client.get("/api/v1/todos?category=工作")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]["items"]) == 1
        assert data["data"]["items"][0]["content"] == "完成项目报告"
    
    def test_get_todos_by_tags(self, client, sample_todos):
        """测试按标签查询待办事项"""
        response = client.get("/api/v1/todos?tags=重要")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]["items"]) == 1
    
    def test_get_todo_by_id(self, client, sample_todos):
        """测试按ID查询单个待办事项"""
        response = client.get(f"/api/v1/todos/{sample_todos[0].id}")
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert data["data"]["id"] == sample_todos[0].id
        assert data["data"]["content"] == "完成项目报告"
    
    def test_get_todo_not_found(self, client):
        """测试查询不存在的待办事项"""
        response = client.get("/api/v1/todos/999")
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 404
        assert "不存在" in data["msg"]

class TestTransactionAPI:
    """交易记录API测试"""
    
    def test_get_transactions_success(self, client, sample_transactions):
        """测试成功查询交易记录列表"""
        response = client.get("/api/v1/transactions")
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert data["msg"] == "查询成功"
        assert len(data["data"]["items"]) == 3
        assert data["data"]["pagination"]["total"] == 3
    
    def test_get_transactions_pagination(self, client, sample_transactions):
        """测试交易记录列表分页查询"""
        response = client.get("/api/v1/transactions?page=1&size=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]["items"]) == 2
        assert data["data"]["pagination"]["total_pages"] == 2
    
    def test_get_transactions_by_category(self, client, sample_transactions):
        """测试按分类查询交易记录"""
        response = client.get("/api/v1/transactions?category=餐饮")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]["items"]) == 1
        assert data["data"]["items"][0]["amount"] == -150.00
    
    def test_get_transactions_by_type_income(self, client, sample_transactions):
        """测试按收入类型查询交易记录"""
        response = client.get("/api/v1/transactions?transaction_type=income")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]["items"]) == 1
        assert data["data"]["items"][0]["amount"] == 5000.00
    
    def test_get_transactions_by_type_expense(self, client, sample_transactions):
        """测试按支出类型查询交易记录"""
        response = client.get("/api/v1/transactions?transaction_type=expense")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]["items"]) == 2
    
    def test_get_transactions_by_tags(self, client, sample_transactions):
        """测试按标签查询交易记录"""
        response = client.get("/api/v1/transactions?tags=月度")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]["items"]) == 1
    
    def test_get_transaction_by_id(self, client, sample_transactions):
        """测试按ID查询单个交易记录"""
        response = client.get(f"/api/v1/transactions/{sample_transactions[0].id}")
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert data["data"]["id"] == sample_transactions[0].id
        assert data["data"]["amount"] == 5000.00
    
    def test_get_transaction_not_found(self, client):
        """测试查询不存在的交易记录"""
        response = client.get("/api/v1/transactions/999")
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 404
        assert "不存在" in data["msg"]
    
    def test_get_transactions_invalid_month_format(self, client):
        """测试无效的月份格式"""
        response = client.get("/api/v1/transactions?month=2024/12")
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 400
        assert "月份格式" in data["msg"]
