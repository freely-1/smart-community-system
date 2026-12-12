import sqlite3
from typing import Optional, List
import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))  # 从announcement_management向上三级到项目根目录
sys.path.insert(0, project_root)
from src.core.auth_management.auth_models import UserAuth, UserRole
from src.core.resident_management.db_connection import DBConnection
from src.core.resident_management.db_crud import dict_from_row

def dict_to_user_auth(row_dict: dict) -> UserAuth:
    """字典转 UserAuth 对象"""
    return UserAuth(
        user_id=row_dict["user_id"],
        id_card=row_dict["id_card"],
        username=row_dict["username"],
        password=row_dict["password"],
        role=UserRole(row_dict["role"])
    )

def add_user_auth(user_auth: UserAuth) -> bool:
    """新增用户账号"""
    sql = """
    INSERT INTO user_auth (id_card, username, password, role, create_time)
    VALUES (?, ?, ?, ?, ?);
    """
    auth_dict = user_auth.to_dict()
    params = (
        auth_dict["id_card"],
        auth_dict["username"],
        auth_dict["password"],
        auth_dict["role"],
        auth_dict["create_time"]
    )
    
    try:
        with DBConnection() as db:
            db.execute(sql, params)
            print(f"✅ 新增用户账号成功：用户名 {user_auth.username}（角色：{user_auth.role.desc}）")
            return True
    except sqlite3.IntegrityError as e:
        if "UNIQUE constraint failed: user_auth.id_card" in str(e):
            raise Exception(f"身份证号「{user_auth.id_card}」已关联账号，不可重复创建")
        elif "UNIQUE constraint failed: user_auth.username" in str(e):
            raise Exception(f"用户名「{user_auth.username}」已存在，换用其他用户名")
        else:
            raise Exception(f"新增账号失败（约束冲突）：{str(e)}")
    except Exception as e:
        raise Exception(f"新增账号失败：{str(e)}")

def get_user_auth_by_username(username: str) -> Optional[UserAuth]:
    """按用户名查询账号"""
    sql = "SELECT * FROM user_auth WHERE username = ?;"
    with DBConnection() as db:
        cursor = db.execute(sql, (username.strip(),))
        row = cursor.fetchone()
        return dict_to_user_auth(dict_from_row(row)) if row else None

def validate_login(username: str, password: str) -> Optional[UserAuth]:
    """登录校验"""
    user_auth = get_user_auth_by_username(username)
    if not user_auth:
        return None
    if user_auth.password != password.strip():
        return None
    return user_auth

def get_user_auths_by_role(role: UserRole) -> List[UserAuth]:
    """按角色查询用户"""
    sql = "SELECT * FROM user_auth WHERE role = ? ORDER BY create_time DESC;"
    with DBConnection() as db:
        cursor = db.execute(sql, (role.value,))
        rows = cursor.fetchall()
        return [dict_to_user_auth(dict_from_row(row)) for row in rows]

# 测试函数
def test_auth_crud():
    """测试权限 CRUD 功能"""
    try:
        from src.core.auth_management.auth_schema import initialize_auth_system
        initialize_auth_system()
        
        # 测试登录
        login_result = validate_login("admin", "Admin123")
        if login_result:
            print(f"✅ 登录测试成功：{login_result.username} ({login_result.role.desc})")
        else:
            print("❌ 登录测试失败")
            
    except Exception as e:
        print(f"❌ 权限 CRUD 测试失败: {e}")

if __name__ == "__main__":
    test_auth_crud()