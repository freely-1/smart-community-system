from enum import Enum
from datetime import datetime
from typing import Optional, Dict
import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))  # 从announcement_management向上三级到项目根目录
sys.path.insert(0, project_root)
from src.core.resident_management.db_connection import DBConnection
from src.core.resident_management.db_crud import dict_from_row

class UserRole(Enum):
    """用户角色枚举：管理员（全权限）、普通居民（有限权限）"""
    ADMIN = "admin"
    RESIDENT = "resident"
    
    @property
    def desc(self) -> str:
        """角色中文描述"""
        desc_map = {"admin": "管理员", "resident": "普通居民"}
        return desc_map[self.value]

class UserAuth:
    """用户权限模型：存储账号密码、角色，严格关联居民表"""
    
    def __init__(
        self,
        id_card: str,
        username: str,
        password: str,
        role: UserRole,
        user_id: Optional[int] = None
    ):
        # 1. 身份证号校验
        self.id_card = id_card.strip()
        if not self._check_resident_exists():
            raise ValueError(f"身份证号「{self.id_card}」未在居民系统登记，无法创建账号")

        # 2. 用户名校验
        self.username = username.strip()
        if not (3 <= len(self.username) <= 20):
            raise ValueError("用户名长度需为 3-20 字")

        # 3. 密码校验
        self.password = password.strip()
        if len(self.password) < 6:
            raise ValueError("密码长度需≥6 位")

        # 4. 角色校验
        if not isinstance(role, UserRole):
            raise ValueError("角色需为 UserRole 枚举值")
        self.role = role
        self.user_id = user_id

    def _check_resident_exists(self) -> bool:
        """校验身份证号是否在居民表存在"""
        from src.core.resident_management.db_crud import get_resident_by_id_card
        return get_resident_by_id_card(self.id_card) is not None

    def to_dict(self) -> Dict[str, any]:
        """转换为字典"""
        return {
            "user_id": self.user_id,
            "id_card": self.id_card,
            "username": self.username,
            "password": self.password,
            "role": self.role.value,
            "create_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }