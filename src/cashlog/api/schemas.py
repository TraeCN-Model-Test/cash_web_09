"""API响应模型和数据模式定义"""
from typing import Generic, List, Optional, TypeVar
from pydantic import BaseModel, Field

# 泛型类型变量
T = TypeVar("T")

class ApiResponse(BaseModel, Generic[T]):
    """统一API响应模型"""
    code: int = Field(..., description="状态码，200表示成功，其他表示错误")
    data: Optional[T] = Field(None, description="业务数据")
    msg: str = Field(..., description="提示信息")

    class Config:
        schema_extra = {
            "example": {
                "code": 200,
                "data": {},
                "msg": "操作成功"
            }
        }

class PaginationInfo(BaseModel):
    """分页信息模型"""
    page: int = Field(..., description="当前页码")
    size: int = Field(..., description="每页数量")
    total: int = Field(..., description="总记录数")
    total_pages: int = Field(..., description="总页数")

    class Config:
        schema_extra = {
            "example": {
                "page": 1,
                "size": 20,
                "total": 100,
                "total_pages": 5
            }
        }

class PaginatedResponse(BaseModel, Generic[T]):
    """分页响应模型"""
    items: List[T] = Field(..., description="当前页数据列表")
    pagination: PaginationInfo = Field(..., description="分页信息")

class TodoItem(BaseModel):
    """待办事项数据模型"""
    id: int = Field(..., description="待办事项ID")
    content: str = Field(..., description="待办事项内容")
    category: str = Field(..., description="分类")
    status: str = Field(..., description="状态：待办/进行中/已完成")
    tags: Optional[str] = Field(None, description="标签，多个标签用逗号分隔")
    deadline: Optional[str] = Field(None, description="截止时间，格式：YYYY-MM-DD HH:MM:SS")
    created_at: str = Field(..., description="创建时间，格式：YYYY-MM-DD HH:MM:SS")
    updated_at: Optional[str] = Field(None, description="更新时间，格式：YYYY-MM-DD HH:MM:SS")
    transaction_id: Optional[int] = Field(None, description="关联的交易ID")

    class Config:
        schema_extra = {
            "example": {
                "id": 1,
                "content": "完成项目报告",
                "category": "工作",
                "status": "doing",
                "tags": "重要,紧急",
                "deadline": "2024-12-31 18:00:00",
                "created_at": "2024-12-01 10:00:00",
                "updated_at": "2024-12-02 14:30:00",
                "transaction_id": 5
            }
        }

class TransactionItem(BaseModel):
    """交易记录数据模型"""
    id: int = Field(..., description="交易记录ID")
    amount: float = Field(..., description="金额，正数为收入，负数为支出")
    category: str = Field(..., description="分类")
    tags: Optional[str] = Field(None, description="标签，多个标签用逗号分隔")
    notes: Optional[str] = Field(None, description="备注")
    created_at: str = Field(..., description="创建时间，格式：YYYY-MM-DD HH:MM:SS")
    updated_at: Optional[str] = Field(None, description="更新时间，格式：YYYY-MM-DD HH:MM:SS")

    class Config:
        schema_extra = {
            "example": {
                "id": 1,
                "amount": 5000.00,
                "category": "工资",
                "tags": "收入,月度",
                "notes": "12月份工资",
                "created_at": "2024-12-01 10:00:00",
                "updated_at": "2024-12-01 10:00:00"
            }
        }
