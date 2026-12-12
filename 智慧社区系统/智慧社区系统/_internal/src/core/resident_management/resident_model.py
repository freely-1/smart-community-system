#src\core\resident_management\resident_model.py
import json
from datetime import datetime
from typing import Dict, Any
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), '../../..'))
from src.core.exceptions import ValidationError, BusinessLogicError

class Resident:
    """
    居民类 - 使用统一异常处理
    """
    
    def __init__(self, name: str, id_card: str, address: str):
        self._name = None
        self._id_card = None
        self._address = None
        
        # 使用setter进行验证
        self.name = name
        self.id_card = id_card
        self.address = address
    
    @property
    def name(self) -> str:
        return self._name
    
    @name.setter
    def name(self, value: str):
        if not value or not value.strip():
            raise ValidationError("居民姓名不能为空！")
        self._name = value.strip()
    
    @property
    def id_card(self) -> str:
        return self._id_card
    
    @id_card.setter
    def id_card(self, value: str):
        if not self._validate_id_card(value):
            raise ValidationError(f"身份证号 {value} 不合法！")
        self._id_card = value
    
    @property
    def address(self) -> str:
        return self._address
    
    @address.setter
    def address(self, value: str):
        if not value or not value.strip():
            raise ValidationError("居民住址不能为空！")
        self._address = value.strip()
    
    def _validate_id_card(self, id_card: str) -> bool:
        """验证身份证号合法性"""
        # 1. 长度和字符验证
        if len(id_card) != 18:
            print(f"身份证号必须是18位，当前为{len(id_card)}位")
            return False
            
        if not (id_card[:17].isdigit() and (id_card[17].isdigit() or id_card[17].upper() == "X")):
            print("身份证号格式不正确：前17位必须是数字，最后一位可以是数字或X")
            return False
        
        # 2. 出生日期验证
        birth_date_str = id_card[6:14]
        try:
            birth_date = datetime.strptime(birth_date_str, "%Y%m%d")
            if birth_date > datetime.now() or birth_date.year < 1900:
                print("身份证号中的出生日期不能晚于当前日期")
                return False
        except ValueError:
            print("身份证号中的出生日期格式不正确")
            return False
        
        # 3. 校验位验证
        weight_factors = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
        check_code_map = ["1", "0", "X", "9", "8", "7", "6", "5", "4", "3", "2"]
        
        total = sum(int(id_card[i]) * weight_factors[i] for i in range(17))
        expected_check = check_code_map[total % 11]
        actual_check = id_card[17].upper()
        
        return actual_check == expected_check
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典（用于JSON序列化和数据库操作）"""
        return {
            "name": self.name,
            "id_card": self.id_card,
            "address": self.address
        }
    
    def to_json(self) -> str:
        """序列化为JSON字符串"""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)
    
    @classmethod
    def from_json(cls, json_str: str) -> "Resident":
        """从JSON字符串反序列化"""
        try:
            resident_dict = json.loads(json_str)
            return cls.from_dict(resident_dict)
        except json.JSONDecodeError as e:
            raise ValidationError(f"JSON格式错误：{str(e)}")
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Resident":
        """从字典创建Resident对象"""
        required_fields = ["name", "id_card", "address"]
        for field in required_fields:
            if field not in data:
                raise ValidationError(f"缺少必要字段: {field}")
        
        return cls(
            name=data["name"],
            id_card=data["id_card"],
            address=data["address"]
        )

class ResidentManager:
    """居民管理类 - 使用统一异常处理"""
    
    def __init__(self):
        self._residents = []
    
    def add_resident(self, resident: Resident) -> bool:
        """新增居民"""
        # 检查是否已存在
        for existing in self._residents:
            if existing.id_card == resident.id_card:
                raise BusinessLogicError(f"身份证号 {resident.id_card} 已存在")
        
        self._residents.append(resident)
        return True
    
    def get_resident_by_id_card(self, id_card: str) -> Resident:
        """根据身份证号查询居民"""
        for resident in self._residents:
            if resident.id_card == id_card:
                return resident
        raise BusinessLogicError(f"未找到身份证号 {id_card} 的居民")
    
    def update_resident_address(self, id_card: str, new_address: str) -> bool:
        """更新居民住址"""
        resident = self.get_resident_by_id_card(id_card)
        resident.address = new_address
        return True
    
    def search_residents(self, keyword: str, search_field: str = "name") -> list:
        """搜索居民"""
        if search_field not in ["name", "address"]:
            raise ValidationError("搜索字段只能是 'name' 或 'address'")
        
        if not keyword.strip():
            raise ValidationError("搜索关键字不能为空")
        
        results = []
        for resident in self._residents:
            if search_field == "name" and keyword.lower() in resident.name.lower():
                results.append(resident)
            elif search_field == "address" and keyword.lower() in resident.address.lower():
                results.append(resident)
        
        return results

# 测试代码
if __name__ == "__main__":
    try:
        # 测试正常情况
        resident = Resident("张三", "452225197103040052", "北京市东城区XX小区")
        print("✅ 居民对象创建成功")
        
        # 测试序列化
        json_str = resident.to_json()
        print(f"JSON: {json_str}")
        
        # 测试异常情况
        try:
            Resident("", "452225197103040052", "北京市东城区XX小区")
        except ValidationError as e:
            print(f"✅ 正确捕获验证错误: {e}")
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")