"""API模块初始化"""
from fastapi import FastAPI
from fastapi_pagination import add_pagination

from cashlog.api.v1.todo import router as todo_router
from cashlog.api.v1.transaction import router as transaction_router

def create_app() -> FastAPI:
    """创建FastAPI应用实例"""
    app = FastAPI(
        title="CashLog API",
        description="个人记账和待办事项管理API",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc"
    )

    # 注册v1版本路由
    app.include_router(
        todo_router,
        prefix="/api/v1",
        tags=["待办事项"]
    )
    app.include_router(
        transaction_router,
        prefix="/api/v1",
        tags=["交易记录"]
    )

    # 添加分页支持
    add_pagination(app)

    return app
