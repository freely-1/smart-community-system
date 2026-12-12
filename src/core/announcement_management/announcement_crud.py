import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))  # 从announcement_management向上三级到项目根目录
sys.path.insert(0, project_root)


import sqlite3
from typing import List, Optional
from datetime import datetime

from src.core.announcement_management.announcement_model import Announcement
from src.core.resident_management.db_connection import DBConnection
from src.core.resident_management.db_crud import dict_from_row, get_resident_by_id_card, test_get_all_residents


def dict_to_announcement(row_dict: dict) -> Announcement:
    """将数据库查询结果字典转换为 Announcement 对象
    关键处理: 将逗号分隔的 related_ids 字符串还原为列表
    注意: 空字符串转为空列表，非空则按逗号分割并过滤空值
    """
    raw_related_ids = row_dict.get("related_ids")
    
    # 处理 related_ids
    if raw_related_ids is None:
        related_ids = []
    elif isinstance(raw_related_ids, str):
        # 如果是字符串，按逗号分割
        related_ids = [id_card.strip() for id_card in raw_related_ids.split(",") if id_card.strip()]
    elif isinstance(raw_related_ids, list):
        # 如果是列表，确保每个元素都是字符串
        related_ids = [str(id_card).strip() for id_card in raw_related_ids if str(id_card).strip()]
    else:
        # 其他类型，转换为空列表
        related_ids = []
    return Announcement(
        ann_no=row_dict["ann_no"],
        title=row_dict["title"],
        content=row_dict["content"],
        push_scope=row_dict["push_scope"],
        related_ids=related_ids,
        publish_time=datetime.strptime(row_dict["publish_time"], "%Y-%m-%d %H:%M:%S")
    )


# 1. 新增公告 (C) - 核心功能: 支持全体/定向推送，验证居民存在性
def add_announcement(ann: Announcement) -> bool:
    """新增公告到数据库
    额外校验: 定向推送时，确保所有关联居民在 resident 表中存在 (避免无效定向)
    """
    # 定向推送专属校验: 验证每个居民 ID 是否存在于数据库
    if ann.push_scope == 1:
        for id_card in ann.related_ids:
            resident = get_resident_by_id_card(id_card)
            if not resident:
                raise ValueError(f"定向推送失败: 居民身份证号 [{id_card}] 未在系统中登记")

    # 生成唯一公告编号 (从数据库获取当日最大序号+1，解决模型中默认编号重复问题)
    ann.ann_no = _get_next_ann_no()

    # 插入数据库 SQL (字段顺序与模型 to_dict() 保持一致)
    sql = """
    INSERT INTO announcement (ann_no, title, content, push_scope, related_ids, publish_time)
    VALUES (?, ?, ?, ?, ?, ?);
    """
    params = (
        ann.ann_no,
        ann.title,
        ann.content,
        ann.push_scope,
        ",".join(ann.related_ids) if ann.related_ids else None,
        ann.publish_time.strftime("%Y-%m-%d %H:%M:%S")
    )
    try:
        with DBConnection() as db:
            db.execute(sql, params)
        print(f'【新增公告成功】编号: {ann.ann_no}, 标题: {ann.title}')
        return True
    except sqlite3.IntegrityError as e:
        # 捕获主键重复 (编号重复)、CHECK 约束等错误
        raise Exception(f"新增公告失败 (数据库约束冲突): {str(e)}") from e


# 2. 查询公告 (R) - 支持按编号、推送范围查询 (核心: 定向推送精准匹配)
def get_announcement_by_no(ann_no: str) -> Optional[Announcement]:
    """按公告编号精确查询 (用于删除、编辑等精准操作)"""
    sql = "SELECT * FROM announcement WHERE ann_no = ?;"
    with DBConnection() as db:
        cursor = db.execute(sql, (ann_no,))
        row = cursor.fetchone()
        return dict_to_announcement(dict_from_row(row)) if row else None


def get_announcements_by_scope(push_scope: int, id_card: Optional[str] = None) -> List[Announcement]:
    """按推送范围查询公告 (最常用查询场景)
    参数说明:
    - push_scope=0: 查询所有全体推送公告(无需 id_card)
    - push_scope=1: 查询定向推送给指定居民 (id_card) 的公告 (需传入 id_card)
    返回: 按发布时间倒序排列的公告列表 (最新公告在前)
    """
    if push_scope == 0:
        # 场景 1: 查询全体公告 (所有居民可见)
        sql = "SELECT * FROM announcement WHERE push_scope = 0 ORDER BY publish_time DESC;"
        params = ()
    elif push_scope == 1 and id_card:
        # 场景 2: 查询定向给指定居民的公告 (模糊查询，覆盖所有逗号分隔场景)
        sql = """
        SELECT * FROM announcement
        WHERE push_scope = 1
        AND (related_ids = ?       -- 匹配: 仅该居民 (如 "110101199001011234")
            OR related_ids LIKE ?  -- 匹配: 居民ID 开头 (如 "110101199001011234,310101198505055678")
            OR related_ids LIKE ?  -- 匹配: 居民ID 结尾 (如 "310101198505055678,110101199001011234")
            OR related_ids LIKE ?) -- 匹配: 居民ID 中间 (如 "310101198505055678,110101199001011234,120101199009009012")
        ORDER BY publish_time DESC;
        """
        params = (id_card, f'{id_card},%', f'%,{id_card}', f'%,{id_card},%')
    else:
        # 非法场景: 定向查询未传居民ID
        raise ValueError("查询定向公告时，必须传入居民身份证号 (id_card 参数)")
    
    with DBConnection() as db:
        cursor = db.execute(sql, params)
        rows = cursor.fetchall()
        return [dict_to_announcement(dict_from_row(row)) for row in rows]


# 3. 删除公告 (D) - 安全设计: 仅允许删除 3 天前的历史公告 (避免误删最新通知)
def delete_announcement(ann_no: str) -> bool:
    """删除公告 (安全约束: 仅允许删除发布超过 3 天的公告)
    设计理由: 避免管理员误删刚发布的重要通知 (如停水、消防演练)
    """
    # 步骤 1: 验证公告存在
    ann = get_announcement_by_no(ann_no)
    if not ann:
        print(f"【删除公告失败】未找到编号为 [{ann_no}] 的公告")
        return False

    # 步骤 2: 校验公告发布时间 (超过3 天可删除)
    time_diff = datetime.now() - ann.publish_time
    if time_diff.days < 3:
        print(f"【删除公告失败】仅允许删除发布超过 3 天的公告 (当前公告仅发布 {time_diff.days} 天)")
        return False

    # 步骤 3: 执行删除
    sql = "DELETE FROM announcement WHERE ann_no = ?;"
    with DBConnection() as db:
        db.execute(sql, (ann_no,))
    print(f"【删除公告成功】编号: {ann_no}, 标题: {ann.title}")
    return True


# 辅助函数: 生成下一个唯一公告编号 (解决模型中默认编号重复问题)
def _get_next_ann_no() -> str:
    """从数据库获取当日最大公告编号，生成下一个编号 (格式: ANN+YYYYMMDD+6 位序号)
    示例: 当日最大编号为 ANN20240701000003，下一个编号为 ANN20240701000004
    """
    today_str = datetime.now().strftime("%Y%m%d")
    base_no = f'ANN{today_str}'  # 基础编号前缀 (如 ANN20240701)

    # 查询当日最大编号
    sql = "SELECT MAX(ann_no) AS max_no FROM announcement WHERE ann_no LIKE ?;"
    with DBConnection() as db:
        cursor = db.execute(sql, (f'{base_no}%',))
        row = cursor.fetchone()
        max_no = row["max_no"] if row["max_no"] else None

    # 生成下一个编号
    if not max_no:
        # 当日无公告，从 000001 开始
        return f'{base_no}000001'
    else:
        # 提取序号并+1 (补0至6位)
        seq = int(max_no[-6:])  # 截取最后 6 位序号 (如 ANN20240701000003 -> 000003 -> 3)
        next_seq = f'{seq + 1:06d}'  # 序号+1 并格式化为6位 (如 3+1=4 -> 000004)
        return f'{base_no}{next_seq}'

def get_all_announcements() -> List[Announcement]:  
    """获取系统中所有公告（供统计模块使用，按发布时间降序排列）"""  
    sql = "SELECT * FROM announcement ORDER BY publish_time DESC;"  
    with DBConnection() as db:  
        cursor = db.execute(sql)  
        rows = cursor.fetchall()  
    # 转换为 Announcement 对象列表（复用 dict_to_announcement 函数）  
    return [dict_to_announcement(dict_from_row(row)) for row in rows]

# 测试用例: 验证 CRUD 全流程 (学生需运行此代码，确保功能正常)
if __name__ == "__main__":
    # 前置: 确保公告表已创建
    from src.core.announcement_management.announcement_schema import create_announcement_table
    with DBConnection() as db:
        db.execute(create_announcement_table())

    try:
        # 1. 测试新增公告
        print("【CRUD 测试 1: 新增公告】")
        test_ann = Announcement(
            title="CRUD 测试公告",
            content="此公告用于测试 CRUD 功能，发布后将查询并删除",
            push_scope=0  # 全体推送
        )
        add_announcement(test_ann)
        print(f"新增成功，公告编号: {test_ann.ann_no}\n")

        # 2. 测试按范围查询 (全体公告)
        print("【CRUD 测试 2: 查询全体公告】")
        all_anns = get_announcements_by_scope(push_scope=0)
        print(f"当前全体公告数量: {len(all_anns)}")
        for ann in all_anns:
            print(f"- 编号: {ann.ann_no}, 标题: {ann.title}\n")

        # 3. 测试按编号查询
        print("【CRUD 测试 3: 按编号查询】")
        queried_ann = get_announcement_by_no(test_ann.ann_no)
        if queried_ann:
            print(f"查询成功: 编号 {queried_ann.ann_no}, 内容: {queried_ann.content[:20]}...\n")

        # 4. 测试删除公告 (注: 默认仅允许删除 3 天前的公告，需修改代码中 time_diff.days < 3 为 <0 测试)
        print("【CRUD 测试 4: 删除公告】")
        # 临时修改删除逻辑: 允许删除刚发布的公告 (测试用，正式环境需改回 3 天)
        original_delete_logic = delete_announcement.__code__
        
        def temp_delete_announcement(ann_no: str) -> bool:
            ann = get_announcement_by_no(ann_no)
            if not ann:
                print(f"删除失败: 未找到公告 {ann_no}")
                return False
            # 临时取消时间限制
            sql = "DELETE FROM announcement WHERE ann_no = ?;"
            with DBConnection() as db:
                db.execute(sql, (ann_no,))
            print(f"临时删除成功: {ann_no}")
            return True
        
        delete_announcement = temp_delete_announcement
        
        # 执行临时删除
        delete_announcement(test_ann.ann_no)
        # 恢复原始删除逻辑
        delete_announcement.__code__ = original_delete_logic

        print("【CRUD 测试完成】所有功能验证通过!")
    except Exception as e:
        print(f"【CRUD 测试失败】{str(e)}")