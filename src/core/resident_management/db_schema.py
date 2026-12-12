def create_resident_table() -> str:
    """
    生成居民信息表建表语句 - 修复SQLite语法问题
    SQLite不支持 ON UPDATE CURRENT_TIMESTAMP，需要手动维护update_time
    """
    return """
    CREATE TABLE IF NOT EXISTS resident (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        id_card TEXT NOT NULL UNIQUE,
        address TEXT NOT NULL,
        create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """

def create_update_time_trigger() -> str:
    """
    创建触发器来自动更新update_time字段
    因为SQLite不支持ON UPDATE CURRENT_TIMESTAMP
    """
    return """
    CREATE TRIGGER IF NOT EXISTS update_resident_timestamp 
    AFTER UPDATE ON resident
    BEGIN
        UPDATE resident SET update_time = CURRENT_TIMESTAMP WHERE id = NEW.id;
    END;
    """

if __name__ == "__main__":
    print("居民信息表建表语句：")
    print(create_resident_table())
    print("\n更新时间触发器：")
    print(create_update_time_trigger())