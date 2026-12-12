def create_activity_table() -> str:
    """创建活动表（activity）：存储活动基础信息，含字段约束"""
    return """
    CREATE TABLE IF NOT EXISTS activity (
        activity_no TEXT PRIMARY KEY, -- 活动编号（主键，唯一标识）
        name TEXT NOT NULL, -- 活动名称（非空）
        activity_date DATE NOT NULL, -- 活动日期（仅日期，格式YYYY-MM-DD）
        location TEXT NOT NULL, -- 活动地点（非空）
        max_people INTEGER NOT NULL CHECK (max_people >= 5), -- 人数上限≥5
        status INTEGER NOT NULL CHECK (status IN (0, 1, 2)), -- 状态仅允许0/1/2
        description TEXT, -- 活动描述（可选，允许为空）
        create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP -- 活动创建时间（自动记录）
    );
    """

def create_activity_signup_table() -> str:
    """创建活动表 SQL：包含活动核心属性与状态字段"""
    return """
    CREATE TABLE IF NOT EXISTS activity (
        activity_no TEXT PRIMARY KEY,      -- 活动编号（格式 ACT20240917000001）
        name TEXT NOT NULL,                -- 活动名称（如"中秋联欢会"）
        activity_date TEXT NOT NULL,       -- 活动日期（YYYY-MM-DD）
        location TEXT NOT NULL,            -- 活动地点
        max_people INTEGER NOT NULL,       -- 人数上限
        status INTEGER NOT NULL,           -- 活动状态（0-未开始，1-报名中，2-已结束）
        description TEXT,                  -- 活动描述
        signup_start_time TEXT,            -- 新增：开放报名时间
        activity_start_time TEXT,          -- 新增：活动开始时间
        activity_end_time TEXT,            -- 新增：活动结束时间
        CHECK (length(activity_no) = 18),  -- 编号长度固定 18 位
        CHECK (max_people >= 5),           -- 人数上限≥5
        CHECK (status IN (0, 1, 2))        -- 状态仅允许 0,1,2
    );
    """

# 表创建测试：生成数据表（学员需运行此代码，在数据库中创建表结构）
if __name__ == "__main__":
    # 复用前序单元数据库连接类
    import sys
    import os
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))  # 从announcement_management向上三级到项目根目录
    sys.path.insert(0, project_root)

    from src.core.resident_management.db_connection import DBConnection
    try:
        with DBConnection() as db:
            # 执行表创建 SQL
            db.execute(create_activity_table())
            db.execute(create_activity_signup_table())
            print("活动表（activity）、报名表（activity_signup）创建成功！")
            print("提示：用 SQLiteStudio 打开数据库，确认表结构与约束是否正确")
    except Exception as e:
        print(f"表创建失败：{str(e)}")