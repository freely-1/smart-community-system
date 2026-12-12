import sqlite3
from typing import List, Optional
from datetime import datetime
import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))
sys.path.insert(0, project_root)

from src.core.repair_management.repair_model import Repair
from src.core.resident_management.db_connection import DBConnection
from src.core.resident_management.db_crud import get_resident_by_id_card, dict_from_row


def dict_to_repair(row_dict: dict) -> Repair:
    """将数据库行转换为Repair对象"""
    # 处理create_time字段
    create_time = row_dict.get("create_time")
    if isinstance(create_time, str):
        create_time = datetime.strptime(create_time, "%Y-%m-%d %H:%M:%S")
    
    return Repair(
        repair_no=row_dict["repair_no"],
        id_card=row_dict["id_card"],
        content=row_dict["content"],
        status=row_dict["status"],
        create_time=create_time
    )

def add_repair(repair: Repair) -> bool:
    """新增报修单"""
    # 检查居民是否存在
    resident = get_resident_by_id_card(repair.id_card)
    if not resident:
        raise ValueError(f"新增失败: 身份证号{repair.id_card}对应的居民不存在")
    
    # 生成报修单号
    repair.repair_no = _get_next_repair_no()
    
    print(f"🔍 调用后 repair.repair_no = {repair.repair_no}")
    print(f"🔍 准备插入报修单: {repair.repair_no}, 居民: {repair.id_card}")
    
    sql = """
    INSERT INTO repair (repair_no, id_card, content, status, create_time)
    VALUES (?, ?, ?, ?, ?);
    """
    params = (
        repair.repair_no,
        repair.id_card,
        repair.content,
        repair.status,
        repair.create_time.strftime("%Y-%m-%d %H:%M:%S") if repair.create_time else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    
    try:
        with DBConnection() as db:
            db.execute(sql, params)
        print(f"新增报修单成功: {repair.repair_no} (居民: {resident.name})")
        return True
    except sqlite3.IntegrityError as e:
        if "UNIQUE constraint failed" in str(e):
            raise Exception(f"报修单号 {repair.repair_no} 已存在") from e
        else:
            raise Exception(f"新增失败 (约束冲突): {str(e)}") from e
    except Exception as e:
        raise Exception(f"新增失败: {str(e)}") from e

def get_repair_by_no(repair_no: str) -> Optional[Repair]:
    """根据报修单号查询"""
    sql = "SELECT * FROM repair WHERE repair_no = ?;"
    with DBConnection() as db:
        cursor = db.execute(sql, (repair_no,))
        row = cursor.fetchone()
        if row:
            row_dict = dict_from_row(row)
            return dict_to_repair(row_dict)
        return None

def get_repairs_by_id_card(id_card: str) -> List[Repair]:
    """根据身份证号查询报修记录"""
    if not get_resident_by_id_card(id_card):
        raise ValueError(f"查询失败: 身份证号{id_card}对应的居民不存在")
    
    sql = "SELECT * FROM repair WHERE id_card = ? ORDER BY create_time DESC;"
    with DBConnection() as db:
        cursor = db.execute(sql, (id_card,))
        rows = cursor.fetchall()
        repairs = []
        for row in rows:
            row_dict = dict_from_row(row)
            repairs.append(dict_to_repair(row_dict))
        return repairs

def get_repairs_by_status(status: str) -> List[Repair]:
    """根据状态查询报修记录"""
    if status not in Repair.LEGAL_STATUSES:
        raise ValueError(f"查询失败: 状态{status}不合法，仅允许{Repair.LEGAL_STATUSES}")
    
    sql = "SELECT * FROM repair WHERE status = ? ORDER BY create_time DESC;"
    with DBConnection() as db:
        cursor = db.execute(sql, (status,))
        rows = cursor.fetchall()
        repairs = []
        for row in rows:
            row_dict = dict_from_row(row)
            repairs.append(dict_to_repair(row_dict))
        return repairs

def update_repair_status(repair_no: str, new_status: str) -> bool:
    """更新报修状态"""
    repair = get_repair_by_no(repair_no)
    if not repair:
        print(f"更新失败: 未找到报修单{repair_no}")
        return False
        
    if not repair.update_status(new_status):
        print(f"更新失败: 状态{new_status}不合法")
        return False
        
    sql = "UPDATE repair SET status = ?, update_time = CURRENT_TIMESTAMP WHERE repair_no = ?;"
    params = (new_status, repair_no)
    
    try:
        with DBConnection() as db:
            cursor = db.execute(sql, params)
            success = cursor.rowcount > 0
        
        if success:
            print(f"报修单{repair_no}状态更新至{new_status}")
        else:
            print(f"更新失败: 未找到报修单{repair_no}")
        
        return success
    except Exception as e:
        print(f"更新失败: {str(e)}")
        return False

def delete_repair(repair_no: str) -> bool:
    """删除报修单"""
    repair = get_repair_by_no(repair_no)
    if not repair:
        print(f"删除失败: 未找到报修单{repair_no}")
        return False
        
    if repair.status not in ["已完成", "已取消"]:
        print(f"删除失败: 仅允许删除'已完成'或'已取消'状态的报修单 (当前状态: {repair.status})")
        return False
        
    sql = "DELETE FROM repair WHERE repair_no = ?;"
    
    try:
        with DBConnection() as db:
            cursor = db.execute(sql, (repair_no,))
            success = cursor.rowcount > 0
        
        if success:
            print(f"删除报修单成功 {repair_no}")
        else:
            print(f"删除失败: 未找到报修单{repair_no}")
        
        return success
    except Exception as e:
        print(f"删除失败: {str(e)}")
        return False

def _get_next_repair_no() -> str:
    """生成下一个报修单号"""
    today_str = datetime.now().strftime("%Y%m%d")
    base_no = f'REP{today_str}'
    
    sql = "SELECT MAX(repair_no) AS max_no FROM repair WHERE repair_no LIKE ?;"
    with DBConnection() as db:
        cursor = db.execute(sql, (f'{base_no}%',))
        row = cursor.fetchone()
        max_no = dict_from_row(row)["max_no"] if row else None
        
    if not max_no:
        return f'{base_no}000001'
    else:
        seq = int(max_no[-6:])
        next_seq = f'{seq + 1:06d}'
        return f'{base_no}{next_seq}'


'''
def get_all_repairs() -> List[Repair]:
    """获取所有报修记录"""
    sql = "SELECT * FROM repair ORDER BY create_time DESC;"
    with DBConnection() as db:
        cursor = db.execute(sql)
        rows = cursor.fetchall()
        repairs = []
        for row in rows:
            row_dict = dict_from_row(row)
            repairs.append(dict_to_repair(row_dict))
        return repairs
'''
def get_all_repairs() -> List[Repair]:
    '''获取系统中所有报修单'''
    sql = "SELECT * FROM repair ORDER BY create_time DESC;"
    with DBConnection() as db:
        cursor = db.execute(sql)
        rows = cursor.fetchall()
        return [dict_to_repair(dict_from_row(row)) for row in rows]


if __name__ == "__main__":
    # 先创建表
    from src.core.repair_management.repair_schema import create_repair_table
    try:
        with DBConnection() as db:
            db.execute(create_repair_table())
        print("✅ 报修单表创建成功")
    except Exception as e:
        print(f"❌ 建表失败: {str(e)}")
        # 继续测试，可能表已存在

    
    test_id_card = "452225197103040052"
    test_content = "厨房水龙头损坏，无法出水"
    
    try:
        print("\n1. 测试新增报修单...")
        repair = Repair(id_card=test_id_card, content=test_content)
        success = add_repair(repair)
        if success:
            print(f"✅ 新增成功，报修单号: {repair.repair_no}")
        
        print("\n2. 测试按单号查询...")
        queried_repair = get_repair_by_no(repair.repair_no)
        if queried_repair:
            print(f"✅ 查询结果: {queried_repair.to_dict()}")
        
        print("\n3. 测试按居民身份证号查询...")
        id_card_repairs = get_repairs_by_id_card(test_id_card)
        print(f"✅ 该居民报修单数量: {len(id_card_repairs)}")
        
        print("\n4. 测试按状态查询 (待受理)...")
        pending_repairs = get_repairs_by_status("待受理")
        print(f"✅ 待受理报修单数量: {len(pending_repairs)}")
        
        print("\n5. 测试更新状态 (待受理→维修中)...")
        if update_repair_status(repair.repair_no, "维修中"):
            updated_repair = get_repair_by_no(repair.repair_no)
            print(f"✅ 更新后状态: {updated_repair.status}")
        
        print("\n6. 测试删除报修单 (先更新为已完成)...")
        update_repair_status(repair.repair_no, "已完成")
        if delete_repair(repair.repair_no):
            result = get_repair_by_no(repair.repair_no)
            print(f"✅ 删除后查询: {result is None} (应返回True)")
        
        print("\n🎉 所有测试完成!")
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()