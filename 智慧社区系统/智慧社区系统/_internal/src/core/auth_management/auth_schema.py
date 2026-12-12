import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))  # 从announcement_management向上三级到项目根目录
sys.path.insert(0, project_root)
def create_auth_table() -> str:
    """创建用户权限表"""
    return """
    CREATE TABLE IF NOT EXISTS user_auth (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        id_card TEXT NOT NULL UNIQUE,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        role TEXT NOT NULL CHECK (role IN ('admin','resident')),
        create_time TIMESTAMP NOT NULL,
        FOREIGN KEY (id_card) REFERENCES resident(id_card) ON DELETE CASCADE
    );
    """

# 初始化权限表和默认管理员
def initialize_auth_system():
    """初始化权限系统"""
    try:
        from src.core.resident_management.db_connection import DBConnection
        with DBConnection() as db:
            db.execute(create_auth_table())
            print("✅ 用户权限表创建成功")
            
        # 创建默认管理员账号（如果不存在）
        from src.core.auth_management.auth_crud import add_user_auth, get_user_auth_by_username
        from src.core.auth_management.auth_models import UserAuth, UserRole
        
        # 检查管理员账号是否已存在
        existing_admin = get_user_auth_by_username("admin")
        if not existing_admin:
            # 确保居民表中存在管理员对应的身份证号
            from src.core.resident_management.db_crud import get_resident_by_id_card, add_resident
            from src.core.resident_management.resident_model import Resident
            
            admin_resident = get_resident_by_id_card("452225195706192515")
            if not admin_resident:
                # 创建管理员对应的居民记录
                admin_resident = Resident(
                    name="系统管理员",
                    id_card="452225195706192515",
                    address="社区管理中心"
                )
                add_resident(admin_resident)
                print("✅ 创建管理员居民记录")
            
            # 创建管理员账号
            admin_auth = UserAuth(
                id_card="452225195706192515",
                username="admin",
                password="Admin123",
                role=UserRole.ADMIN
            )
            add_user_auth(admin_auth)
            print("✅ 默认管理员账号创建成功")
        
        # 创建测试居民账号（如果不存在）
        existing_resident_user = get_user_auth_by_username("user_6789")
        if not existing_resident_user:
            # 确保居民表中存在测试居民
            from src.core.resident_management.db_crud import get_resident_by_id_card, add_resident
            from src.core.resident_management.resident_model import Resident
            
            test_resident = get_resident_by_id_card("371003198109179818")
            if not test_resident:
                # 创建测试居民记录
                test_resident = Resident(
                    name="测试居民",
                    id_card="371003198109179818",
                    address="3号楼-103"
                )
                add_resident(test_resident)
                print("✅ 创建测试居民记录")
            
            # 创建居民账号
            resident_auth = UserAuth(
                id_card="371003198109179818",
                username="user_6789",
                password="User6789",
                role=UserRole.RESIDENT
            )
            add_user_auth(resident_auth)
            print("✅ 测试居民账号创建成功")

    except Exception as e:
        print(f"⚠️ 权限系统初始化警告: {e}")
            
    except Exception as e:
        print(f"⚠️ 权限系统初始化警告: {e}")

if __name__ == "__main__":
    initialize_auth_system()