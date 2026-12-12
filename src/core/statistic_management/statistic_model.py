# src/core/statistic_management/statistic_model.py
from datetime import datetime, timedelta  
from typing import Dict, List, Tuple  
import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))
sys.path.insert(0, project_root)

# 导入CRUD函数
from src.core.resident_management.db_crud import get_all_residents_simple, get_resident_by_id_card  
from src.core.repair_management.repair_crud import get_all_repairs
from src.core.announcement_management.announcement_crud import get_all_announcements
from src.core.resident_management.db_connection import DBConnection
from src.core.resident_management.db_crud import dict_from_row

# 修复导入：使用绝对导入而不是相对导入
try:
    from src.core.statistic_management.data_adapter import DataAdapter
except ImportError:
    # 如果绝对导入失败，尝试直接导入
    try:
        from data_adapter import DataAdapter
    except ImportError:
        # 创建临时的DataAdapter类
        class DataAdapter:
            @staticmethod
            def extract_repairs_data(raw_data):
                if isinstance(raw_data, list):
                    return raw_data
                elif isinstance(raw_data, dict):
                    if 'repairs' in raw_data:
                        return raw_data['repairs']
                    elif 'data' in raw_data:
                        return raw_data['data']
                return []
            
            @staticmethod
            def extract_announcements_data(raw_data):
                if isinstance(raw_data, list):
                    return raw_data
                elif isinstance(raw_data, dict):
                    if 'announcements' in raw_data:
                        return raw_data['announcements']
                    elif 'data' in raw_data:
                        return raw_data['data']
                return []

class StatisticModel:  
    """社区数据统计模型（使用统一数据适配器）"""  

    @staticmethod  
    def get_resident_total() -> int:  
        """统计系统登记居民总数"""
        # 使用专门为统计模块设计的简化版本
        residents = get_all_residents_simple()
        return len(residents)

    @staticmethod  
    def get_resident_by_building() -> Dict[str, int]:  
        """按楼栋统计居民数量，并按楼栋号排序"""
        building_count: Dict[str, int] = {}  
        # 使用专门为统计模块设计的简化版本
        residents = get_all_residents_simple()

        for resident in residents:  
            address = resident.address.strip()
            if "号楼" in address:  
                building = address.split("号楼")[0] + "号楼"  
                building_count[building] = building_count.get(building, 0) + 1
        
        # 按楼栋号排序
        def extract_building_number(building_name):
            """从楼栋名称中提取数字部分"""
            import re
            # 提取数字，例如从"1号楼"中提取1
            numbers = re.findall(r'\d+', building_name)
            return int(numbers[0]) if numbers else 0
        
        # 按楼栋号排序并转换为有序字典
        sorted_items = sorted(building_count.items(), key=lambda x: extract_building_number(x[0]))
        return dict(sorted_items) 

    @staticmethod  
    def get_repair_status_distribution() -> Dict[str, int]:  
        """统计报修单状态分布"""
        status_count = {"待受理": 0, "维修中": 0, "已完成": 0, "已取消": 0}  
        raw_data = get_all_repairs()
        repairs = DataAdapter.extract_repairs_data(raw_data)

        for repair in repairs:  
            if repair.status in status_count:  
                status_count[repair.status] += 1  
        return status_count  

    @staticmethod  
    def get_announcement_trend(days: int = 30) -> List[Tuple[str, int]]:  
        """统计近N天公告发布趋势"""
        trend_data: List[Tuple[str, int]] = []  
        start_date = datetime.now() - timedelta(days=days)  

        sql = """  
        SELECT DATE(publish_time) AS publish_date, COUNT(*) AS count  
        FROM announcement  
        WHERE publish_time >= ?  
        GROUP BY DATE(publish_time)  
        ORDER BY publish_date ASC;  
        """  

        with DBConnection() as db:  
            cursor = db.execute(sql, (start_date.strftime("%Y-%m-%d %H:%M:%S"),))  
            rows = cursor.fetchall()  
            for row in rows:  
                row_dict = dict_from_row(row)  
                trend_data.append((row_dict["publish_date"], row_dict["count"]))  

        # 补全无公告的日期
        all_dates = [(start_date + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(days)]  
        complete_trend: List[Tuple[str, int]] = []  

        for date in all_dates:  
            count = next((cnt for dt, cnt in trend_data if dt == date), 0)  
            complete_trend.append((date, count))  

        return complete_trend  

    @staticmethod  
    def get_top3_repair_building() -> List[Tuple[str, int]]:  
        """统计报修量 TOP3 的楼栋"""
        repair_building: Dict[str, int] = {}  
        raw_data = get_all_repairs()
        repairs = DataAdapter.extract_repairs_data(raw_data)

        for repair in repairs:  
            resident = get_resident_by_id_card(repair.id_card)  
            if resident and "号楼" in resident.address:  
                building = resident.address.split("号楼")[0] + "号楼"  
                repair_building[building] = repair_building.get(building, 0) + 1  

        sorted_building = sorted(repair_building.items(), key=lambda x: x[1], reverse=True)  
        return sorted_building[:3] if len(sorted_building) >= 3 else sorted_building  

# 测试：验证统计模型
if __name__ == "__main__":  
    print("=" * 50)  
    print(" [1. 居民总数统计] ")  
    total = StatisticModel.get_resident_total()
    print(f"系统登记居民总数：{total} 人\n")  
    
    print(" [2. 按楼栋居民分布统计] ")  
    building_dist = StatisticModel.get_resident_by_building()  
    for building, count in building_dist.items():  
        print(f"- {building} : {count} 人")  
    print()  
    
    print(" [3. 报修单状态分布统计] ")  
    repair_status = StatisticModel.get_repair_status_distribution()  
    for status, count in repair_status.items():  
        print(f"- {status} : {count} 条")  
    print()  
    
    print("【4. 近7天公告发布趋势统计】")  
    ann_trend = StatisticModel.get_announcement_trend(days=7)  
    for date, count in ann_trend:  
        print(f"- {date} : 发布 {count} 条公告")  
    print()  
    
    print("【5. 报修量TOP3 楼栋统计】")  
    top3_building = StatisticModel.get_top3_repair_building()  
    if top3_building:  
        for idx, (building, count) in enumerate(top3_building, 1):  
            print(f"- 第{idx}名 : {building} ({count} 条报修) ")  
    else:  
        print("- 暂无报修数据")  
    print("=" * 50)