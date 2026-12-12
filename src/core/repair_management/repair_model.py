#src\core\repair_management\repair_model.py
import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))
sys.path.insert(0, project_root)

from datetime import datetime
from src.core.resident_management.resident_model import Resident

class Repair:
    """物业报修单数据模型"""
    LEGAL_STATUSES = ["待受理", "维修中", "已完成", "已取消"]

    LEGAL_TRANSITIONS = {
        "待受理": ["维修中", "已取消"],
        "维修中": ["已完成", "已取消"],
        "已完成": [],
        "已取消": []
    }
    
    def __init__(
        self,
        id_card: str,
        content: str,
        status: str = "待受理",
        repair_no: str = None,
        create_time: datetime = None
    ):
        self.id_card = id_card
        try:
            Resident(name="临时验证", id_card=self.id_card, address="临时地址")
        except ValueError as e:
            raise ValueError(f"居民身份证号不合法: {str(e)}") from e
            
        self.content = content
        if not self.content:
            raise ValueError("报修内容不能为空")
            
        if status not in self.LEGAL_STATUSES:
            raise ValueError(f'初始状态{status}不合法，仅允许{self.LEGAL_STATUSES}')
        self.status = status
        
        self.create_time = create_time or datetime.now()  
        self.repair_no = repair_no if repair_no else self._generate_repair_no()
    
    def _generate_repair_no(self) -> str:
        date_str = self.create_time.strftime("%Y%m%d")
        return f'REP{date_str}000001'
    
    def update_status(self, new_status: str) -> bool:
        if new_status not in self.LEGAL_STATUSES:
            print(f"状态更新失败: 目标状态{new_status}不合法")
            return False
            
        if new_status not in self.LEGAL_TRANSITIONS[self.status]:
            print(f"状态更新失败: 不允许从{self.status}转换到{new_status}")
            return False
            
        old_status = self.status
        self.status = new_status
        print(f"状态更新成功: {self.repair_no}从{old_status}转换到{new_status}")
        return True
        
    def to_dict(self) -> dict:
        return {
            "repair_no": self.repair_no,
            "id_card": self.id_card,
            "content": self.content,
            "status": self.status,
            "create_time": self.create_time.strftime("%Y-%m-%d %H:%M:%S")
        }

if __name__ == "__main__":
    try:
        print("1. 测试创建合法报修单...")
        repair = Repair(
            id_card="452225197103040052",
            content="家中卫生间漏水，需维修"
        )
        print(f"创建成功: {repair.to_dict()}\n")
        
        print("2. 测试合法状态流转 (待受理→维修中)...")
        repair.update_status("维修中")
        print(f"流转后状态: {repair.status}\n")
        
        print("3. 测试合法状态流转 (维修中→已完成)...")
        repair.update_status("已完成")
        print(f"流转后状态: {repair.status}\n")
        
        print("4. 测试非法状态流转 (已完成→维修中)...")
        repair.update_status("维修中")
        print(f"流转后状态: {repair.status}\n")
        
        print("5. 测试非法身份证号 (17位)...")
        Repair(
            id_card="452225197103040052",
            content="测试非法身份证号"
        )
    except ValueError as e:
        print(f"\n测试失败 (符合预期): {str(e)}")