# src/core/shared/crud_response.py
"""
统一的CRUD响应格式
"""
from typing import List, Any, Dict, TypedDict, Optional

class CRUDResponse(TypedDict):
    """统一的CRUD响应格式"""
    success: bool              # 操作是否成功
    message: str               # 操作消息
    data: Optional[List[Any]]  # 数据列表
    total_count: int           # 总记录数
    current_count: int         # 当前返回记录数

def create_success_response(data: List[Any] = None, message: str = "操作成功") -> CRUDResponse:
    """创建成功响应"""
    data_list = data or []
    return {
        'success': True,
        'message': message,
        'data': data_list,
        'total_count': len(data_list),
        'current_count': len(data_list)
    }

def create_error_response(message: str = "操作失败") -> CRUDResponse:
    """创建错误响应"""
    return {
        'success': False,
        'message': message,
        'data': None,
        'total_count': 0,
        'current_count': 0
    }