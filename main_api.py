"""API服务启动入口"""
import uvicorn
from cashlog.api import create_app

# 创建FastAPI应用实例
app = create_app()

if __name__ == "__main__":
    """启动API服务"""
    uvicorn.run(
        "main_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
