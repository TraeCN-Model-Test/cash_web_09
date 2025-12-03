"""待办事项API接口"""
from typing import Optional
from fastapi import APIRouter, Depends, Query, Path
from sqlalchemy.orm import Session
from fastapi_pagination import Page, Params, paginate

from cashlog.models.db import get_db, init_db
from cashlog.services.todo_service import TodoService
from cashlog.api.schemas import ApiResponse, PaginatedResponse, TodoItem



router = APIRouter()

@router.get("/todos", summary="查询待办事项列表", description="查询待办事项列表，支持按状态、分类、标签、截止时间筛选，支持分页")
async def get_todos(
    status: Optional[str] = Query(None, description="状态筛选，可选值：todo/doing/done"),
    category: Optional[str] = Query(None, description="分类筛选"),
    tags: Optional[str] = Query(None, description="标签筛选，多个标签用逗号分隔"),
    deadline_before: Optional[str] = Query(None, description="截止时间之前，格式：YYYY-MM-DD"),
    deadline_after: Optional[str] = Query(None, description="截止时间之后，格式：YYYY-MM-DD"),
    page: int = Query(1, ge=1, description="页码，默认为1"),
    size: int = Query(20, ge=1, le=100, description="每页数量，默认为20，最大100"),
    db: Session = Depends(get_db)
) -> ApiResponse[PaginatedResponse[TodoItem]]:
    """
    查询待办事项列表
    - **status**: 状态筛选（todo/doing/done）
    - **category**: 分类筛选
    - **tags**: 标签筛选，多个标签用逗号分隔
    - **deadline_before**: 截止时间之前（YYYY-MM-DD）
    - **deadline_after**: 截止时间之后（YYYY-MM-DD）
    - **page**: 页码
    - **size**: 每页数量
    
    响应示例：
    ```json
    {
        "code": 200,
        "data": {
            "items": [
                {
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
            ],
            "pagination": {
                "page": 1,
                "size": 20,
                "total": 1,
                "total_pages": 1
            }
        },
        "msg": "查询成功"
    }
    ```
    """
    try:
        # 构建筛选条件
        filters = {}
        if status:
            filters["status"] = status
        if category:
            filters["category"] = category
        if tags:
            filters["tags"] = tags
        if deadline_before:
            filters["deadline_before"] = deadline_before
        if deadline_after:
            filters["deadline_after"] = deadline_after

        # 查询待办事项
        todos = TodoService.get_todos(db, **filters)

        # 转换为TodoItem列表
        todo_items = []
        for todo in todos:
            todo_items.append(TodoItem(
                id=todo.id,
                content=todo.content,
                category=todo.category,
                status=todo.status_text,
                tags=todo.tags,
                deadline=todo.deadline.strftime("%Y-%m-%d %H:%M:%S") if todo.deadline else None,
                created_at=todo.created_at.strftime("%Y-%m-%d %H:%M:%S") if todo.created_at else None,
                updated_at=todo.updated_at.strftime("%Y-%m-%d %H:%M:%S") if todo.updated_at else None,
                transaction_id=todo.transaction_id
            ))

        # 分页处理
        params = Params(page=page, size=size)
        paginated_data = paginate(todo_items, params)

        # 构建分页响应
        pagination_info = {
            "page": page,
            "size": size,
            "total": len(todo_items),
            "total_pages": (len(todo_items) + size - 1) // size if len(todo_items) > 0 else 0
        }

        paginated_response = PaginatedResponse(
            items=paginated_data.items,
            pagination=pagination_info
        )

        return ApiResponse(
            code=200,
            data=paginated_response,
            msg="查询成功"
        )
    except ValueError as e:
        return ApiResponse(
            code=400,
            data=None,
            msg=str(e)
        )
    except Exception as e:
        return ApiResponse(
            code=500,
            data=None,
            msg=f"查询失败：{str(e)}"
        )

@router.get("/todos/{todo_id}", summary="查询单个待办事项", description="根据ID查询单个待办事项的详细信息")
async def get_todo(
    todo_id: int = Path(..., description="待办事项ID"),
    db: Session = Depends(get_db)
) -> ApiResponse[TodoItem]:
    """
    根据ID查询单个待办事项
    - **todo_id**: 待办事项ID
    
    响应示例：
    ```json
    {
        "code": 200,
        "data": {
            "id": 1,
            "content": "完成项目报告",
            "category": "工作",
            "status": "doing",
            "tags": "重要,紧急",
            "deadline": "2024-12-31 18:00:00",
            "created_at": "2024-12-01 10:00:00",
            "updated_at": "2024-12-02 14:30:00",
            "transaction_id": 5
        },
        "msg": "查询成功"
    }
    ```
    """
    try:
        todo = TodoService.get_todo_by_id(db, todo_id)
        if not todo:
            return ApiResponse(
                code=404,
                data=None,
                msg=f"待办事项ID {todo_id} 不存在"
            )

        todo_item = TodoItem(
            id=todo.id,
            content=todo.content,
            category=todo.category,
            status=todo.status_text,
            tags=todo.tags,
            deadline=todo.deadline.strftime("%Y-%m-%d %H:%M:%S") if todo.deadline else None,
            created_at=todo.created_at.strftime("%Y-%m-%d %H:%M:%S") if todo.created_at else None,
            updated_at=todo.updated_at.strftime("%Y-%m-%d %H:%M:%S") if todo.updated_at else None,
            transaction_id=todo.transaction_id
        )

        return ApiResponse(
            code=200,
            data=todo_item,
            msg="查询成功"
        )
    except Exception as e:
        return ApiResponse(
            code=500,
            data=None,
            msg=f"查询失败：{str(e)}"
        )
