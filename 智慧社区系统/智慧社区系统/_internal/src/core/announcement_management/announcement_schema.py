# 单元六 1.2 公告表 (announcement) 设计
# (src/core/announcement_management/announcement_schema.py)

def create_announcement_table() -> str:
    """创建公告表 (announcement) SQL 语句 (适配公告模型字段，确保数据完整性)
    关键设计说明:
    1. 非强制外键: 不设置强制外键关联 resident 表，避免居民信息删除导致历史公告失效;
    2. CHECK 约束: 确保推送范围与定向 ID 的逻辑一致性(全体推送时ID 为空，定向推送时需非空)
    3. update_time: 自动记录状态更新时间，便于公告修改追溯(后续可扩展公告编辑功能)
    """
    return """
    CREATE TABLE IF NOT EXISTS announcement (
        ann_no TEXT PRIMARY KEY, -- 公告编号 (主键，唯一标识，格式: ANN+YYYYMMDD+6 位序号)
        title TEXT NOT NULL, -- 公告标题 (非空，对应模型 title 字段)
        content TEXT NOT NULL, -- 公告内容 (非空，对应模型 content 字段)
        push_scope INTEGER NOT NULL CHECK (push_scope IN (0, 1)), -- 推送范围 (0-全体，1-定向)
        related_ids TEXT, -- 定向居民ID (逗号分隔字符串，对应模型 related_ids)
        publish_time TIMESTAMP NOT NULL, -- 发布时间 (对应模型 publish_time 字段)
        update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP, -- 自动更新时间
        
        -- 逻辑校验约束: 确保推送范围与定向 ID 的一致性
        CONSTRAINT valid_related_ids CHECK (
            (push_scope = 0 AND related_ids IS NULL) OR -- 全体推送: 定向ID 为空
            (push_scope = 1 AND related_ids IS NOT NULL) -- 定向推送: 定向ID 非空
        )
    );
    """

if __name__ == "__main__":
    import sys
    import os
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))
    sys.path.insert(0, project_root)
    from src.core.resident_management.db_connection import DBConnection
    try:
        with DBConnection() as db:
            db.execute(create_announcement_table())
        print('公告表 (announcement) 创建成功 (若表已存在则不重复创建)')
        print("建议: 用 SQLiteStudio 打开数据库，确认表结构与设计一致")
    except Exception as e:
        print(f'创建公告表失败: {str(e)}')
        print("排查方向: 1. 数据库连接是否正常; 2. 前序单元 db_connection.py 是否正常")