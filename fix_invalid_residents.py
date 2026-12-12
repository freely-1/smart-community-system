import sqlite3
import os

def fix_invalid_residents():
    """修复数据库中的非法居民数据"""
    db_path = "data\smart_community.db"  # 根据您的实际数据库路径调整
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 查找并删除身份证号长度不等于18的记录
        cursor.execute("SELECT id_card, name FROM resident WHERE LENGTH(id_card) != 18")
        invalid_records = cursor.fetchall()
        
        if invalid_records:
            print(f"发现 {len(invalid_records)} 条非法居民记录:")
            for id_card, name in invalid_records:
                print(f"  - {name}: {id_card}")
            
            # 删除这些记录
            cursor.execute("DELETE FROM resident WHERE LENGTH(id_card) != 18")
            conn.commit()
            print("✅ 已删除所有非法居民记录")
        else:
            print("✅ 未发现非法居民记录")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")

if __name__ == "__main__":
    fix_invalid_residents()