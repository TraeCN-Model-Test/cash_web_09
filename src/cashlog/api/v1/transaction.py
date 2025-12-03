"""交易记录API接口"""
from typing import Optional
from fastapi import APIRouter, Depends, Query, Path
from sqlalchemy.orm import Session
from fastapi_pagination import Page, Params, paginate

from cashlog.models.db import get_db, init_db
from cashlog.services.transaction_service import TransactionService
from cashlog.api.schemas import ApiResponse, PaginatedResponse, TransactionItem



router = APIRouter()

@router.get("/transactions", summary="查询交易记录列表", description="查询交易记录列表，支持按月份、分类、标签、交易类型筛选，支持分页")
async def get_transactions(
    month: Optional[str] = Query(None, description="月份筛选，格式：YYYY-MM"),
    category: Optional[str] = Query(None, description="分类筛选"),
    tags: Optional[str] = Query(None, description="标签筛选，多个标签用逗号分隔"),
    transaction_type: Optional[str] = Query(None, description="交易类型筛选，可选值：income/expense"),
    page: int = Query(1, ge=1, description="页码，默认为1"),
    size: int = Query(20, ge=1, le=100, description="每页数量，默认为20，最大100"),
    db: Session = Depends(get_db)
) -> ApiResponse[PaginatedResponse[TransactionItem]]:
    """
    查询交易记录列表
    - **month**: 月份筛选（YYYY-MM）
    - **category**: 分类筛选
    - **tags**: 标签筛选，多个标签用逗号分隔
    - **transaction_type**: 交易类型筛选（income/expense）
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
                    "amount": 5000.00,
                    "category": "工资",
                    "tags": "收入,月度",
                    "notes": "12月份工资",
                    "created_at": "2024-12-01 10:00:00",
                    "updated_at": "2024-12-01 10:00:00"
                },
                {
                    "id": 2,
                    "amount": -150.00,
                    "category": "餐饮",
                    "tags": "支出,午餐",
                    "notes": "工作日午餐",
                    "created_at": "2024-12-02 12:30:00",
                    "updated_at": "2024-12-02 12:30:00"
                }
            ],
            "pagination": {
                "page": 1,
                "size": 20,
                "total": 2,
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
        if month:
            filters["month"] = month
        if category:
            filters["category"] = category
        if tags:
            filters["tags"] = tags
        if transaction_type:
            filters["transaction_type"] = transaction_type

        # 查询交易记录
        transactions = TransactionService.get_transactions(db, **filters)

        # 转换为TransactionItem列表
        transaction_items = []
        for transaction in transactions:
            transaction_items.append(TransactionItem(
                id=transaction.id,
                amount=transaction.amount,
                category=transaction.category,
                tags=transaction.tags,
                notes=transaction.notes,
                created_at=transaction.created_at.strftime("%Y-%m-%d %H:%M:%S") if transaction.created_at else None,
                updated_at=transaction.updated_at.strftime("%Y-%m-%d %H:%M:%S") if transaction.updated_at else None
            ))

        # 分页处理
        params = Params(page=page, size=size)
        paginated_data = paginate(transaction_items, params)

        # 构建分页响应
        pagination_info = {
            "page": page,
            "size": size,
            "total": len(transaction_items),
            "total_pages": (len(transaction_items) + size - 1) // size if len(transaction_items) > 0 else 0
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

@router.get("/transactions/{transaction_id}", summary="查询单个交易记录", description="根据ID查询单个交易记录的详细信息")
async def get_transaction(
    transaction_id: int = Path(..., description="交易记录ID"),
    db: Session = Depends(get_db)
) -> ApiResponse[TransactionItem]:
    """
    根据ID查询单个交易记录
    - **transaction_id**: 交易记录ID
    
    响应示例：
    ```json
    {
        "code": 200,
        "data": {
            "id": 1,
            "amount": 5000.00,
            "category": "工资",
            "tags": "收入,月度",
            "notes": "12月份工资",
            "created_at": "2024-12-01 10:00:00",
            "updated_at": "2024-12-01 10:00:00"
        },
        "msg": "查询成功"
    }
    ```
    """
    try:
        transaction = TransactionService.get_transaction_by_id(db, transaction_id)
        if not transaction:
            return ApiResponse(
                code=404,
                data=None,
                msg=f"交易记录ID {transaction_id} 不存在"
            )

        transaction_item = TransactionItem(
            id=transaction.id,
            amount=transaction.amount,
            category=transaction.category,
            tags=transaction.tags,
            notes=transaction.notes,
            created_at=transaction.created_at.strftime("%Y-%m-%d %H:%M:%S") if transaction.created_at else None,
            updated_at=transaction.updated_at.strftime("%Y-%m-%d %H:%M:%S") if transaction.updated_at else None
        )

        return ApiResponse(
            code=200,
            data=transaction_item,
            msg="查询成功"
        )
    except Exception as e:
        return ApiResponse(
            code=500,
            data=None,
            msg=f"查询失败：{str(e)}"
        )
