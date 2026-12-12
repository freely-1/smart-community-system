#src\core\resident_management\db_crud.py
import sqlite3
from typing import Optional, List, Dict, Any
import sys
import os

# 修正导入路径
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.join(current_dir, '../../..')
sys.path.insert(0, project_root)

from src.core.resident_management.resident_model import Resident
from src.core.resident_management.db_connection import DBConnection, DatabaseError, initialize_database
from src.core.exceptions import ValidationError, BusinessLogicError, NotFoundError, DuplicateError

def cleanup_test_data():
    """清理测试数据 - 增强版本"""
    test_id_card = "452225197103040052"
    
    try:
        # 先检查是否存在
        with DBConnection() as db:
            # 检查是否有外键引用
            cursor = db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name != 'resident';")
            tables = [row[0] for row in cursor.fetchall()]
            
            # 如果有其他表，先删除相关记录
            for table in tables:
                try:
                    # 检查表是否有resident_id_card或类似字段
                    cursor = db.execute(f"PRAGMA table_info({table})")
                    columns = [col[1] for col in cursor.fetchall()]
                    
                    # 如果找到可能的外键字段，尝试删除相关记录
                    foreign_key_columns = [col for col in columns if 'resident' in col.lower() or 'id_card' in col.lower()]
                    
                    for fk_col in foreign_key_columns:
                        try:
                            db.execute(f"DELETE FROM {table} WHERE {fk_col} = ?", (test_id_card,))
                            print(f"✅ 已清理{table}表中的相关数据")
                        except Exception:
                            # 忽略外键删除错误，继续尝试其他方式
                            pass
                            
                except Exception:
                    continue
            
            # 最后删除resident表中的记录
            sql = "DELETE FROM resident WHERE id_card = ?;"
            params = (test_id_card,)
            cursor = db.execute(sql, params)
            
            if cursor.rowcount > 0:
                print(f"✅ 已清理测试数据：{test_id_card}")
            else:
                print(f"ℹ️ 测试数据不存在：{test_id_card}")
                
    except Exception as e:
        print(f"清理测试数据时出错：{e}")

def check_resident_exists(id_card: str) -> bool:
    """检查居民是否已存在"""
    sql = "SELECT 1 FROM resident WHERE id_card = ?;"
    params = (id_card,)
    
    with DBConnection() as db:
        cursor = db.execute(sql, params)
        return cursor.fetchone() is not None

def dict_from_row(row: sqlite3.Row) -> dict:
    """将sqlite3.Row结果转为字典"""
    return dict(row) if row else {}

# 1. 新增居民 - 修复版本
def add_resident(resident: Resident) -> int:
    """新增居民到数据库"""
    
    # 先检查是否已存在
    if check_resident_exists(resident.id_card):
        raise Exception(f"❌ 新增失败：身份证号 {resident.id_card} 已存在")
    
    sql = """
    INSERT INTO resident (name, id_card, address)
    VALUES (?, ?, ?);
    """
    params = (resident.name, resident.id_card, resident.address)
    
    try:
        with DBConnection() as db:
            cursor = db.execute(sql, params)
            print(f"✅ 新增成功：{resident.name}（身份证号：{resident.id_card}）")
            return cursor.lastrowid
    except sqlite3.IntegrityError as e:
        if "UNIQUE constraint failed" in str(e):
            raise Exception(f"❌ 新增失败：身份证号 {resident.id_card} 已存在") from e
        else:
            raise Exception(f"❌ 新增失败：数据完整性错误 - {str(e)}") from e
    except Exception as e:
        raise Exception(f"❌ 新增居民异常：{str(e)}") from e

# 2. 查询居民
def get_resident_by_id_card(id_card: str) -> Optional[Resident]:
    """按身份证号精确查询"""
    sql = "SELECT * FROM resident WHERE id_card = ?;"
    params = (id_card,)
    
    with DBConnection() as db:
        cursor = db.execute(sql, params)
        row = cursor.fetchone()
        
        if not row:
            print(f"❌ 未找到身份证号：{id_card}")
            return None
        
        row_dict = dict_from_row(row)
        return Resident(
            name=row_dict["name"],
            id_card=row_dict["id_card"],
            address=row_dict["address"]
        )

def search_resident(keyword: str, field: str = "name") -> List[Resident]:
    """按关键字模糊查询"""
    if field not in ["name", "address"]:
        raise ValueError(f"❌ 无效搜索字段：{field}（仅支持'name'或'address'）")
    
    sql = f"SELECT * FROM resident WHERE {field} LIKE ?;"
    params = (f"%{keyword}%",)
    
    with DBConnection() as db:
        cursor = db.execute(sql, params)
        rows = cursor.fetchall()
        
        residents = [
            Resident(
                name=dict_from_row(row)["name"],
                id_card=dict_from_row(row)["id_card"],
                address=dict_from_row(row)["address"]
            ) for row in rows
        ]
        
        print(f"✅ 模糊查询完成：{field}含'{keyword}'，共找到{len(residents)}条记录")
        return residents

def mask_sensitive_info(info: str, keep_first: int = 4, keep_last: int = 2) -> str:
    """
    敏感信息脱敏处理
    
    Args:
        info: 需要脱敏的信息（如身份证号、手机号等）
        keep_first: 保留前几位
        keep_last: 保留后几位
    
    Returns:
        脱敏后的字符串
    """
    if not info or len(info) < (keep_first + keep_last):
        return info
    
    first_part = info[:keep_first]
    last_part = info[-keep_last:]
    star_count = len(info) - (keep_first + keep_last)
    
    return f"{first_part}{'*' * star_count}{last_part}"


# 3. 修改居民住址
def update_resident_address(id_card: str, new_address: str) -> bool:
    """修改居民住址"""
    if not new_address.strip():
        raise ValueError("❌ 新住址不能为空")
    
    # 先检查居民是否存在
    if not check_resident_exists(id_card):
        raise Exception(f"❌ 修改失败：未找到身份证号 {id_card} 的居民")
    
    sql = "UPDATE resident SET address = ? WHERE id_card = ?;"
    params = (new_address.strip(), id_card)
    
    with DBConnection() as db:
        cursor = db.execute(sql, params)
        
        if cursor.rowcount > 0:
            print(f"✅ 修改成功：身份证号{id_card}，新住址：{new_address.strip()}")
            return True
        else:
            print(f"❌ 修改失败：未找到身份证号{id_card}的居民")
            return False

# 4. 删除居民
def delete_resident(id_card: str) -> bool:
    """删除居民"""
    # 先检查居民是否存在
    if not check_resident_exists(id_card):
        raise Exception(f"❌ 删除失败：未找到身份证号 {id_card} 的居民")
    
    sql = "DELETE FROM resident WHERE id_card = ?;"
    params = (id_card,)
    
    try:
        with DBConnection() as db:
            cursor = db.execute(sql, params)
            
            if cursor.rowcount > 0:
                print(f"✅ 删除成功：身份证号{id_card}的居民已移除")
                return True
            else:
                print(f"❌ 删除失败：未找到身份证号{id_card}的居民")
                return False
    except sqlite3.IntegrityError as e:
        if "FOREIGN KEY constraint failed" in str(e):
            raise Exception(f"❌ 删除失败：该居民数据被其他表引用，无法删除") from e
        else:
            raise Exception(f"❌ 删除失败：数据完整性错误 - {str(e)}") from e

def get_all_residents(
    page: int = None, 
    page_size: int = None, 
    sort_by: str = "name", 
    sort_order: str = "ASC"
) -> Dict[str, Any]:
    """
    获取所有居民信息，支持分页和排序
    
    Args:
        page: 页码（从1开始），为None时返回所有记录
        page_size: 每页记录数
        sort_by: 排序字段（name, id_card, address）
        sort_order: 排序方向（ASC, DESC）
    
    Returns:
        Dict: 包含居民列表和分页信息
    """
    
    # 参数验证
    valid_sort_fields = ["name", "id_card", "address"]
    if sort_by not in valid_sort_fields:
        raise ValueError(f"❌ 无效的排序字段：{sort_by}，可选字段：{valid_sort_fields}")
    
    if sort_order.upper() not in ["ASC", "DESC"]:
        raise ValueError("❌ 排序方向必须是 'ASC' 或 'DESC'")
    
    if page is not None and page < 1:
        raise ValueError("❌ 页码必须大于等于1")
    
    if page_size is not None and page_size < 1:
        raise ValueError("❌ 每页记录数必须大于等于1")
    
    # 构建基础查询
    base_sql = "SELECT * FROM resident"
    count_sql = "SELECT COUNT(*) as total FROM resident"
    
    # 添加排序
    order_sql = f" ORDER BY {sort_by} {sort_order}"
    
    # 分页处理
    limit_sql = ""
    params = ()  # 使用元组而不是列表
    
    if page is not None and page_size is not None:
        offset = (page - 1) * page_size
        limit_sql = " LIMIT ? OFFSET ?"
        params = (page_size, offset)  # 使用元组
    
    try:
        with DBConnection() as db:
            # 获取总记录数
            cursor = db.execute(count_sql)
            total_count = cursor.fetchone()[0]
            
            # 获取居民数据
            final_sql = base_sql + order_sql + limit_sql
            cursor = db.execute(final_sql, params)  # params现在是元组
            rows = cursor.fetchall()
            
            # 转换为Resident对象列表
            residents = [
                Resident(
                    name=dict_from_row(row)["name"],
                    id_card=dict_from_row(row)["id_card"],
                    address=dict_from_row(row)["address"]
                ) for row in rows
            ]
            
            # 构建返回结果
            result = {
                "residents": residents,
                "total_count": total_count,
                "current_count": len(residents)
            }
            
            # 添加分页信息
            if page is not None and page_size is not None:
                total_pages = (total_count + page_size - 1) // page_size
                result.update({
                    "page": page,
                    "page_size": page_size,
                    "total_pages": total_pages,
                    "has_previous": page > 1,
                    "has_next": page < total_pages
                })
            
            print(f"✅ 获取居民列表成功：共{total_count}条记录，本次返回{len(residents)}条")
            return result
            
    except Exception as e:
        raise Exception(f"❌ 获取居民列表失败：{str(e)}") from e
def get_all_residents_simple() -> List[Resident]:
    """
    获取所有居民信息的简化版本（不分页）- 专为统计模块设计
    返回格式与其他模块保持一致：List[Resident]
    """
    try:
        with DBConnection() as db:
            cursor = db.execute("SELECT * FROM resident")
            rows = cursor.fetchall()

            residents = []
            for row in rows:
                try:
                    row_dict = dict_from_row(row)
                    # 尝试创建居民对象，如果失败则跳过该记录
                    resident = Resident(
                        name=row_dict["name"],
                        id_card=row_dict["id_card"],
                        address=row_dict["address"]
                    )
                    residents.append(resident)
                    
                except Exception as e:
                    print(f"⚠️ 跳过无效居民记录: {row_dict.get('name', '未知')} - {e}")
                    continue
            print(f"✅ 获取居民列表成功：共{len(residents)}条记录")
            return residents
            
            
    except Exception as e:
        print(f"❌ 获取居民列表失败：{str(e)}")
        return []
def test_get_all_residents():
    """测试获取所有居民功能"""
    try:
        print("=" * 60)
        print("测试获取所有居民功能")
        print("=" * 60)
        
        # 先确保有一些测试数据
        test_residents = [
            Resident(name="张三", id_card="452225197103040052", address="北京市东城区"),
            Resident(name="李四", id_card="452225195706192515", address="北京市西城区"),
            Resident(name="王五", id_card="452225196703290018", address="北京市朝阳区"),
        ]

        # 清理并插入测试数据
        cleanup_test_data()
        for resident in test_residents:
            try:
                add_resident(resident)
            except Exception as e:
                if "已存在" not in str(e):
                    raise e
        
        # 测试1：获取所有居民（不分页）
        print("\n.1. 测试获取所有居民（不分页）")
        all_residents = get_all_residents_simple()
        print(f"✅ 获取到 {len(all_residents)} 条居民记录")
        
        for idx, resident in enumerate(all_residents, 1):
            print(f"   {idx}. {resident.name} | {resident.id_card} | {resident.address}")
        
        # 测试2：分页获取
        print("\n.2. 测试分页获取居民")
        page_result = get_all_residents(page=1, page_size=2, sort_by="name", sort_order="ASC")
        
        print(f"总记录数: {page_result['total_count']}")
        print(f"当前页: {page_result['page']}/{page_result['total_pages']}")
        print(f"每页大小: {page_result['page_size']}")
        print(f"是否有上一页: {page_result['has_previous']}")
        print(f"是否有下一页: {page_result['has_next']}")
        
        print("\n当前页居民列表:")
        for idx, resident in enumerate(page_result["residents"], 1):
            print(f"   {idx}. {resident.name} | {resident.id_card} | {resident.address}")
        
        # 测试3：按身份证号排序
        print("\n.3. 测试按身份证号降序排列")
        sorted_result = get_all_residents(sort_by="id_card", sort_order="DESC")
        print(f"按身份证号降序排列，共 {sorted_result['total_count']} 条记录")
        
        for idx, resident in enumerate(sorted_result["residents"][:3], 1):  # 只显示前3条
            print(f"   {idx}. {resident.name} | {resident.id_card} | {resident.address}")
        
        # 测试4：错误参数测试
        print("\n.4. 测试错误参数处理")
        try:
            get_all_residents(sort_by="invalid_field")
        except ValueError as e:
            print(f"✅ 正确捕获错误: {e}")
        
        # 测试5：空页测试
        print("\n.5. 测试超出范围的页码")
        empty_page_result = get_all_residents(page=10, page_size=5)
        print(f"第10页记录数: {empty_page_result['current_count']}")
        print(f"是否有上一页: {empty_page_result['has_previous']}")
        print(f"是否有下一页: {empty_page_result['has_next']}")
        
        # 清理测试数据
        print("\n.6. 清理测试数据")
        for resident in test_residents:
            try:
                delete_resident(resident.id_card)
            except Exception:
                pass
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
# 测试：CRUD全流程验证
if __name__ == "__main__":
    # 先清理测试数据
    cleanup_test_data()
    
    # 初始化测试居民
    test_resident = Resident(
        name="张三",
        id_card="452225197103040052",
        address="北京市东城区XX小区"
    )
    test_id = test_resident.id_card
    
    try:
        # 1. 新增测试
        print("="*50)
        print("1. 测试新增居民")
        add_id = add_resident(test_resident)
        print(f"✅ 新增成功，主键id：{add_id}\n")
        
        # 2. 精确查询测试
        print("="*50)
        print("2. 测试按身份证号精确查询")
        queried_res = get_resident_by_id_card(test_id)
        if queried_res:
            print(f"✅ 查询结果：姓名={queried_res.name}，住址={queried_res.address}\n")
        
        # 3. 模糊查询测试
        print("="*50)
        print("3. 测试按姓名模糊查询（关键字：张）")
        search_result = search_resident("张", "name")
        for idx, res in enumerate(search_result, 1):
            print(f" {idx}. 姓名={res.name}，身份证号={res.id_card}")
        
        # 4. 修改住址测试
        print("="*50)
        print("4. 测试修改住址")
        new_addr = "北京市朝阳区XX小区2-2-202"
        update_success = update_resident_address(test_id, new_addr)
        if update_success:
            updated_res = get_resident_by_id_card(test_id)
            print(f"✅ 修改后住址：{updated_res.address}\n")
        
        # 5. 测试重复新增（应该失败）
        print("="*50)
        print("5. 测试重复新增（应该失败）")
        try:
            add_resident(test_resident)
        except Exception as e:
            print(f"✅ 预期中的错误：{e}")
        
        # 6. 清理测试数据
        print("="*50)
        print("6. 清理测试数据")
        cleanup_test_data()
        
        print("7. 测试获取所有居民功能")
        test_get_all_residents()
    except Exception as e:
        print(f"\n❌ 测试异常：{str(e)}")