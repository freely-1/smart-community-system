import pytest
import os
import sys
from datetime import date

# 导入项目核心模块
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.resident_management.db_crud import get_resident_by_id_card, add_resident, delete_resident
from src.core.activity_management.activity_crud import add_activity, get_signup_count_by_activity
from src.core.auth_management.auth_crud import validate_login
from src.core.utils.data_backup import DataBackup
from src.core.resident_management.resident_model import Resident
from src.core.activity_management.activity_models import Activity, ActivitySignup
from src.core.activity_management.activity_crud import add_signup

# 测试数据
TEST_ADMIN_USER = ("admin", "Admin123")
TEST_RESIDENT_USER = ("user_6789", "User6789")

# Resident 模型只有3个参数
TEST_RESIDENT_INFO = {
    "id_card": "110101199505056789",
    "name": "测试用户",
    "address": "1号楼1单元101"
}

TEST_ACTIVITY_INFO = {
    "name": "测试活动",
    "activity_date": date.today(),
    "location": "测试场地",
    "max_people": 10,
    "status": 1
}

# --- fixtures ---
@pytest.fixture(scope="module")
def init_test_db():
    """测试前初始化数据库"""
    backup_tool = DataBackup()
    backup_path = backup_tool.backup()
    print(f"原有数据库备份至：{backup_path}")
    
    yield
    
    # 简化恢复逻辑
    try:
        import shutil
        from pathlib import Path
        
        backup_path_obj = Path(backup_path)
        db_file = Path("data/smart_community.db")
        
        # 复制备份文件
        shutil.copy2(str(backup_path_obj), str(db_file))
        print(f"✅ 数据库已恢复至备份状态：{backup_path}")
    except Exception as e:
        print(f"⚠️ 数据库恢复失败：{e}")

@pytest.fixture(scope="function")
def test_resident():
    """创建测试居民"""
    resident = Resident(
        name=TEST_RESIDENT_INFO["name"],
        id_card=TEST_RESIDENT_INFO["id_card"],
        address=TEST_RESIDENT_INFO["address"]
    )
    add_resident(resident)
    yield resident
    
    # 清理居民（这个功能应该存在）
    delete_resident(TEST_RESIDENT_INFO["id_card"])

@pytest.fixture(scope="function")
def test_activity():
    """创建测试活动 - 不进行清理（因为没有删除功能）"""
    activity = Activity(
        name=TEST_ACTIVITY_INFO["name"],
        activity_date=TEST_ACTIVITY_INFO["activity_date"],
        location=TEST_ACTIVITY_INFO["location"],
        max_people=TEST_ACTIVITY_INFO["max_people"],
        status=TEST_ACTIVITY_INFO["status"]
    )
    add_activity(activity)
    yield activity
    
    # 注意：这里没有清理代码，因为活动模块没有删除功能
    # 测试数据会留在数据库中，但这是测试环境，可以接受
    # 或者您可以修改活动状态为"已结束"，而不是删除
    print(f"⚠️ 注意：测试活动 {activity.activity_no} 未删除（活动模块无删除功能）")

# --- 测试用例 ---
def test_admin_login(init_test_db):
    """测试管理员登录"""
    username, password = TEST_ADMIN_USER
    user_auth = validate_login(username, password)
    assert user_auth is not None, "管理员登录失败"
    assert user_auth.role.value == "admin", f"角色错误：{user_auth.role.value}"

def test_resident_login(init_test_db):
    """测试居民登录"""
    username, password = TEST_RESIDENT_USER
    user_auth = validate_login(username, password)
    assert user_auth is not None, "居民登录失败"
    assert user_auth.role.value == "resident", f"角色错误：{user_auth.role.value}"

def test_add_resident(init_test_db, test_resident):
    """测试新增居民"""
    resident = get_resident_by_id_card(TEST_RESIDENT_INFO["id_card"])
    assert resident is not None, "新增居民失败"
    assert resident.name == TEST_RESIDENT_INFO["name"], f"姓名不匹配：{resident.name}"
    assert resident.address == TEST_RESIDENT_INFO["address"], f"地址不匹配：{resident.address}"

def test_activity_signup(init_test_db, test_activity, test_resident):
    """测试活动报名"""
    activity = test_activity
    resident_id = TEST_RESIDENT_INFO["id_card"]
    
    # 创建报名记录
    signup = ActivitySignup(
        id_card=resident_id,
        activity_no=activity.activity_no
    )
    add_signup(signup)
    
    # 验证报名人数
    current_count = get_signup_count_by_activity(activity.activity_no)
    assert current_count == 1, f"报名人数错误：预期 1，实际 {current_count}"

def test_data_backup(init_test_db):
    """测试数据备份"""
    backup_tool = DataBackup()
    backup_path = backup_tool.backup()
    assert os.path.exists(backup_path), f"备份文件不存在：{backup_path}"
    assert os.path.getsize(backup_path) > 0, f"备份文件为空：{backup_path}"

if __name__ == "__main__":
    pytest.main([
        __file__,
        "-v",
        "--html=docs/test_report.html",
        "--self-contained-html"
    ])