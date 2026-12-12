import sqlite3
from datetime import datetime, date
from typing import Optional, List, Dict, Tuple
import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))  # 从announcement_management向上三级到项目根目录
sys.path.insert(0, project_root)

from src.core.resident_management.db_connection import DBConnection
from src.core.resident_management.db_crud import dict_from_row

# 导入当前模块模型类
from src.core.activity_management.activity_models import Activity, ActivitySignup
from src.core.activity_management.config_manager import ActivityConfigManager 
# --- 活动 CRUD 函数 ---
def dict_to_activity(row_dict: Dict[str, any]) -> Activity:
    """字典转 Activity 对象：数据库查询结果转换为模型实例"""
    # 使用 from_db 方法创建实例，跳过日期校验
    # 确保日期字段是字符串格式
    processed_data = {
        "activity_no": row_dict["activity_no"],
        "name": row_dict["name"],
        "activity_date": row_dict["activity_date"],  # 保持原样，让 from_db 处理
        "location": row_dict["location"],
        "max_people": row_dict["max_people"],
        "status": row_dict["status"],
        "description": row_dict["description"],
        "signup_start_time": row_dict.get("signup_start_time"),
        "activity_start_time": row_dict.get("activity_start_time"),
        "activity_end_time": row_dict.get("activity_end_time")
    }
    return Activity.from_db(processed_data)

def _get_next_activity_no(activity_date: date) -> str:
    """生成唯一活动编号：从数据库获取当日最大序号+1，避免重复"""
    date_str = activity_date.strftime("%Y%m%d")
    base_no = f'ACT{date_str}'  # 编号前缀（如 ACT20240917）

    # 查询当日最大活动编号
    sql = "SELECT MAX(activity_no) AS max_no FROM activity WHERE activity_no LIKE ?"
    with DBConnection() as db:
        cursor = db.execute(sql, (f"{base_no}%",))
        row = cursor.fetchone()
        max_no = row["max_no"] if row["max_no"] else None

    # 生成下一个序号（6 位，不足补 0）
    if not max_no:
        return f"{base_no}000001"  # 当日首条活动，序号 000001
    else:
        seq = int(max_no[-6:])  # 提取最后 6 位序号
        next_seq = f"{seq + 1:06d}"  # 序号+1，补 0 至 6 位
        return f"{base_no}{next_seq}"

def add_activity(activity: Activity) -> bool:
    """新增活动：自动生成唯一编号，插入数据库"""
    # 生成唯一活动编号（覆盖模型默认值）
    activity.activity_no = _get_next_activity_no(activity.activity_date)

    # 保存创建时间到配置文件
    config_manager = ActivityConfigManager()
    config_manager.update_activity_created_time(activity.activity_no, activity.created_time)

    # 插入 SQL
    sql = """
    INSERT INTO activity
    (activity_no, name, activity_date, location, max_people, status, description, signup_start_time, activity_start_time, activity_end_time, created_time)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """
    params = (
        activity.activity_no,
        activity.name,
        activity.activity_date.strftime("%Y-%m-%d"),
        activity.location,
        activity.max_people,
        activity.status,
        activity.description,
        activity.signup_start_time.strftime("%Y-%m-%d %H:%M:%S") if activity.signup_start_time else None,
        activity.activity_start_time.strftime("%Y-%m-%d %H:%M:%S") if activity.activity_start_time else None,
        activity.activity_end_time.strftime("%Y-%m-%d %H:%M:%S") if activity.activity_end_time else None,
        activity.created_time.strftime("%Y-%m-%d %H:%M:%S") if activity.created_time else None
    )
    try:
        with DBConnection() as db:
            db.execute(sql, params)
        print(f"新增活动成功！编号：{activity.activity_no}，名称：{activity.name}，创建时间：{activity.created_time}")
        return True
    except sqlite3.IntegrityError as e:
        raise Exception(f"新增活动失败（约束冲突）：{str(e)}") from e

def get_activity_by_no(activity_no: str) -> Optional[Activity]:
    """按编号查询活动：精准定位单条活动信息（用于修改、报名验证）"""
    sql = "SELECT * FROM activity WHERE activity_no = ?;"
    with DBConnection() as db:
        cursor = db.execute(sql, (activity_no,))
        row = cursor.fetchone()
        return dict_to_activity(dict_from_row(row)) if row else None

def get_activities_by_status(status: int) -> List[Activity]:
    """按状态查询活动：批量获取指定状态的活动（如"报名中"的活动）"""
    # 先验证状态合法性
    if status not in Activity.LEGAL_STATUSES:
        raise ValueError(f"活动状态仅支持{Activity.LEGAL_STATUSES}，对应含义：{Activity.STATUS_DESC}")

    # 按活动日期升序排列（近期活动在前）
    sql = "SELECT * FROM activity WHERE status = ? ORDER BY activity_date ASC;"
    with DBConnection() as db:
        cursor = db.execute(sql, (status,))
        rows = cursor.fetchall()
        print(f"查询状态 {status} 的活动，找到 {len(rows)} 条记录")  # 调试信息
        
        activities = []
        for row in rows:
            try:
                activity = dict_to_activity(dict_from_row(row))
                # 检查转换后的活动对象是否有效
                if hasattr(activity, 'activity_no') and activity.activity_no:
                    activities.append(activity)
                else:
                    print(f"跳过无效活动数据: {row}")
            except Exception as e:
                print(f"转换活动数据失败: {e}, 原始数据: {row}")
                continue
        return activities

def update_activity_status(activity_no: str, new_status: int) -> bool:
    """更新活动状态：仅允许正向流转（0→1→2），禁止回退（如已结束→报名中）"""
    # 1. 验证新状态合法性
    if new_status not in Activity.LEGAL_STATUSES:
        raise ValueError(f"新状态{new_status}不合法！仅支持{Activity.LEGAL_STATUSES}")

    # 2. 查询当前状态，验证流线规则
    activity = get_activity_by_no(activity_no)
    if not activity:
        raise Exception(f"未找到编号为{activity_no}的活动")
    if new_status < activity.status:
        raise ValueError(
            f"不允许状态回退！当前状态：{activity.status_text} ({activity.status}) ，目标状态：{Activity.STATUS_DESC[new_status]} ({new_status})"
        )

    # 3. 执行状态更新
    sql = "UPDATE activity SET status = ? WHERE activity_no = ?;"
    with DBConnection() as db:
        db.execute(sql, (new_status, activity_no))
    print(f"活动状态更新成功！编号：{activity_no}，新状态：{Activity.STATUS_DESC[new_status]}")
    return True

# --- 报名 CRUD 函数 ---
def dict_to_signup(row_dict: Dict[str, any]) -> ActivitySignup:
    """字典转 ActivitySignup 对象：数据库查询结果转换为模型实例"""
    return ActivitySignup(
        id_card=row_dict["id_card"],
        activity_no=row_dict["activity_no"],
        signup_time=datetime.strptime(row_dict["signup_time"], "%Y-%m-%d %H:%M:%S")
    )

def add_signup(signup: ActivitySignup) -> bool:
    """新增报名：验证活动状态、人数上限、重复报名，确保报名合规"""
    # 1. 验证活动是否存在且处于"报名中"
    activity = get_activity_by_no(signup.activity_no)
    if not activity:
        raise Exception(f"未找到编号为{signup.activity_no}的活动")
    if activity.status != 1:
        raise Exception(
            f"活动{signup.activity_no}当前状态为{activity.status_text}，仅‘报名中’状态可报名")

    # 2. 验证活动人数是否已满
    current_signup_count = get_signup_count_by_activity(signup.activity_no)
    if current_signup_count >= activity.max_people:
        raise Exception(
            f"活动{signup.activity_no}人数已满！上限{activity.max_people}人，当前已报名{current_signup_count}人"
        )

    # 3. 验证是否重复报名（复合主键也会拦截，但提前校验可返回友好提示）
    if get_signup_by_id_activity(signup.id_card, signup.activity_no):
        raise Exception(
            f"身份证号「{signup.id_card}」已报名活动{signup.activity_no}, 不可重复报名"
        )

    # 4. 执行报名插入
    sql = """
    INSERT INTO activity_signup (id_card, activity_no, signup_time)
    VALUES (?, ?, ?);
    """
    params = (
        signup.id_card,
        signup.activity_no,
        signup.signup_time.strftime("%Y-%m-%d %H:%M:%S")
    )
    try:
        with DBConnection() as db:
            db.execute(sql, params)
        print(f"报名成功！居民 ID: {signup.id_card}, 活动编号: {signup.activity_no}")
        return True
    except sqlite3.IntegrityError as e:
        raise Exception(f"报名失败（约束冲突）：{str(e)}") from e

def get_signup_by_id_activity(id_card: str, activity_no: str) -> Optional[ActivitySignup]:
    """查询指定居民-活动的报名记录：用于验证重复报名"""
    sql = "SELECT * FROM activity_signup WHERE id_card = ? AND activity_no = ?;"
    with DBConnection() as db:
        cursor = db.execute(sql, (id_card, activity_no))
        row = cursor.fetchone()
        return dict_to_signup(dict_from_row(row)) if row else None

def get_signup_count_by_activity(activity_no: str) -> int:
    """统计指定活动的报名人数：用于验证人数上限"""
    sql = "SELECT COUNT(*) AS count FROM activity_signup WHERE activity_no = ?;"
    with DBConnection() as db:
        cursor = db.execute(sql, (activity_no,))
        row = cursor.fetchone()
        return row["count"] if row else 0

def get_signups_by_activity(activity_no: str) -> List[Tuple[ActivitySignup, str]]:
    """查询指定活动的所有报名记录：关联居民姓名，供界面展示（多表 JOIN）""" 
    # 多表关联查询：报名表 JOIN 居民表，获取居民姓名
    sql = """
    SELECT a.*, r.name AS resident_name
    FROM activity_signup a
    JOIN resident r ON a.id_card = r.id_card
    WHERE a.activity_no = ?
    ORDER BY a.signup_time DESC; -- 按报名时间倒序（最新报名在前）
    """
    with DBConnection() as db:
        cursor = db.execute(sql, (activity_no,))
        rows = cursor.fetchall()
        result = []
        for row in rows:
            row_dict = dict_from_row(row)
            # 分离报名信息与居民姓名
            signup_dict = {k: v for k, v in row_dict.items() if k != "resident_name"}
            resident_name = row_dict["resident_name"]
            result.append((dict_to_signup(signup_dict), resident_name))
        return result

def update_activity_table_structure():
    """更新活动表结构，添加新的时间字段"""
    try:
        # 检查表是否存在
        check_sql = "SELECT name FROM sqlite_master WHERE type='table' AND name='activity';"
        with DBConnection() as db:
            cursor = db.execute(check_sql)
            table_exists = cursor.fetchone() is not None
            
            if table_exists:
                # 检查是否已存在新字段
                cursor = db.execute("PRAGMA table_info(activity);")
                columns = [column[1] for column in cursor.fetchall()]
                
                # 添加缺失的字段
                if 'signup_start_time' not in columns:
                    print("添加 signup_start_time 字段...")
                    db.execute("ALTER TABLE activity ADD COLUMN signup_start_time TEXT;")
                
                if 'activity_start_time' not in columns:
                    print("添加 activity_start_time 字段...")
                    db.execute("ALTER TABLE activity ADD COLUMN activity_start_time TEXT;")
                
                if 'activity_end_time' not in columns:
                    print("添加 activity_end_time 字段...")
                    db.execute("ALTER TABLE activity ADD COLUMN activity_end_time TEXT;")
                
                if 'created_time' not in columns:
                    print("添加 created_time 字段...")
                    db.execute("ALTER TABLE activity ADD COLUMN created_time TEXT;")
                    # 为现有记录设置默认创建时间
                    db.execute("UPDATE activity SET created_time = datetime('now') WHERE created_time IS NULL;")
                
                print("活动表结构更新完成！")
            else:
                print("活动表不存在，将创建新表...")
                
    except Exception as e:
        print(f"更新表结构失败: {str(e)}")
    

def get_signups_by_resident(id_card: str) -> List[ActivitySignup]:
    """获取指定居民的所有报名记录"""
    sql = """
    SELECT * FROM activity_signup 
    WHERE id_card = ? 
    ORDER BY signup_time DESC;
    """
    with DBConnection() as db:
        cursor = db.execute(sql, (id_card,))
        rows = cursor.fetchall()
        return [dict_to_signup(dict_from_row(row)) for row in rows] if rows else []

def get_signup_by_resident_activity(id_card: str, activity_no: str) -> Optional[ActivitySignup]:
    """查询指定居民-活动的报名记录"""
    sql = "SELECT * FROM activity_signup WHERE id_card = ? AND activity_no = ?;"
    with DBConnection() as db:
        cursor = db.execute(sql, (id_card, activity_no))
        row = cursor.fetchone()
        return dict_to_signup(dict_from_row(row)) if row else None

def delete_signup(signup_id: int) -> bool:
    """删除报名记录（根据ID）"""
    sql = "DELETE FROM activity_signup WHERE id = ?;"
    try:
        with DBConnection() as db:
            db.execute(sql, (signup_id,))
        return True
    except Exception as e:
        print(f"删除报名记录失败: {e}")
        return False

def delete_signup_by_info(id_card: str, activity_no: str) -> bool:
    """删除报名记录（根据身份证和活动编号）"""
    sql = "DELETE FROM activity_signup WHERE id_card = ? AND activity_no = ?;"
    try:
        with DBConnection() as db:
            db.execute(sql, (id_card, activity_no))
        return True
    except Exception as e:
        print(f"删除报名记录失败: {e}")
        return False

def get_resident_by_id_card(id_card: str):
    """根据身份证号获取居民信息"""
    sql = "SELECT * FROM resident WHERE id_card = ?"
    with DBConnection() as db:
        cursor = db.execute(sql, (id_card,))
        row = cursor.fetchone()
        if row:
            from src.core.resident_management.resident_model import dict_to_resident
            return dict_to_resident(dict_from_row(row))
    return None

# CRUD 测试：验证活动与报名全流程
if __name__ == "__main__":
    # 前置：创建表（若未创建）
    from src.core.activity_management.activity_schema import create_activity_table, create_activity_signup_table
    with DBConnection() as db:
        db.execute(create_activity_table())
        db.execute(create_activity_signup_table())
    
    # 更新表结构（添加新字段）
    update_activity_table_structure()

    try:
        # 1. 新增活动 - 使用未来的日期
        from datetime import date, timedelta, datetime
        future_date = date.today() + timedelta(days=7)  # 7天后的日期
        
        # 创建时间对象
        activity_start_time = datetime.combine(future_date, datetime.min.time().replace(hour=9, minute=0))
        activity_end_time = datetime.combine(future_date, datetime.min.time().replace(hour=17, minute=0))
        signup_start_time = datetime.combine(date.today(), datetime.min.time().replace(hour=0, minute=0))
        
        test_activity = Activity(
            name="手工课：剪纸创作",
            activity_date=future_date,  # 改为未来日期
            location="社区活动室 2 楼",
            max_people=15,
            status=1,  # 开放报名
            signup_start_time=signup_start_time,
            activity_start_time=activity_start_time,
            activity_end_time=activity_end_time
        )
        add_activity(test_activity)

        # 2. 新增报名（需确保身份证号在 resident 表存在）
        test_signup = ActivitySignup(
            id_card="452225195706192515",
            activity_no=test_activity.activity_no
        )
        add_signup(test_signup)

        # 3. 统计活动报名人数
        signup_count = get_signup_count_by_activity(test_activity.activity_no)
        print(f"\n活动{test_activity.activity_no}当前报名人数：{signup_count}人（上限{test_activity.max_people}人）")

        # 4. 查询活动报名列表（含居民姓名）
        signup_list = get_signups_by_activity(test_activity.activity_no)
        print(f"\n活动{test_activity.activity_no}报名列表：")
        for signup, name in signup_list:
            print(f"- 居民：{name} (ID: {signup.id_card[-4:]}****，报名时间:{signup.signup_time.strftime('%Y-%m-%d %H:%M')}")

        # 5. 更新活动状态（报名中→已结束）
        update_activity_status(test_activity.activity_no, 2)
        print(f"\n活动状态更新为：{Activity.STATUS_DESC[2]}")

    except Exception as e:
        print(f"\n测试失败：{str(e)}")

    