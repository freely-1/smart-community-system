# src/core/shared/data_extractor.py
"""
数据提取工具类 - 用于从统一响应格式中提取数据
"""
from typing import List, Any
from .crud_response import CRUDResponse

class DataExtractor:
    """数据提取工具"""
    
    @staticmethod
    def extract_data(response: CRUDResponse) -> List[Any]:
        """从CRUD响应中提取数据列表"""
        if response.get('success') and response.get('data') is not None:
            return response['data']
        else:
            print(f"⚠️ 数据获取失败: {response.get('message', '未知错误')}")
            return []
    
    @staticmethod
    def extract_single_item(response: CRUDResponse) -> Any:
        """从CRUD响应中提取单个数据项"""
        data = DataExtractor.extract_data(response)
        return data[0] if data else None
    
    @staticmethod
    def get_total_count(response: CRUDResponse) -> int:
        """获取总记录数"""
        return response.get('total_count', 0)