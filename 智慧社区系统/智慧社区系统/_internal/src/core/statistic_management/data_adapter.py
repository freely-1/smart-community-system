# src/core/statistic_management/data_adapter.py
"""
数据格式适配器 - 解决各模块CRUD返回格式不一致问题
"""
from typing import List, Any
import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))
sys.path.insert(0, project_root)

class DataAdapter:
    """统一数据格式适配器"""
    
    @staticmethod
    def extract_residents_data(raw_data: Any) -> List[Any]:
        """从居民数据中提取居民对象列表"""
        if isinstance(raw_data, dict):
            # 处理居民数据的字典格式
            if 'residents' in raw_data:
                return raw_data['residents']
            elif 'data' in raw_data:
                return raw_data['data']
            else:
                # 如果没有明确键，尝试找到包含居民对象的列表
                for value in raw_data.values():
                    if isinstance(value, list) and value:
                        first_item = value[0]
                        if hasattr(first_item, 'address'):
                            return value
        elif isinstance(raw_data, list):
            # 直接就是列表格式
            return raw_data
        
        print(f"⚠️ 无法识别的居民数据格式: {type(raw_data)}")
        return []
    
    @staticmethod
    def extract_repairs_data(raw_data: Any) -> List[Any]:
        """从报修数据中提取报修对象列表"""
        if isinstance(raw_data, list):
            return raw_data
        elif isinstance(raw_data, dict):
            if 'repairs' in raw_data:
                return raw_data['repairs']
            elif 'data' in raw_data:
                return raw_data['data']
        
        print(f"⚠️ 无法识别的报修数据格式: {type(raw_data)}")
        return []
    
    @staticmethod
    def extract_announcements_data(raw_data: Any) -> List[Any]:
        """从公告数据中提取公告对象列表"""
        if isinstance(raw_data, list):
            return raw_data
        elif isinstance(raw_data, dict):
            if 'announcements' in raw_data:
                return raw_data['announcements']
            elif 'data' in raw_data:
                return raw_data['data']
        
        print(f"⚠️ 无法识别的公告数据格式: {type(raw_data)}")
        return []