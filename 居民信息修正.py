def update_resident_addresses():
    """批量更新居民住址格式"""
    import sqlite3  # 或其他数据库连接库
    import re
    
    try:
        # 连接数据库
        conn = sqlite3.connect('data\smart_community.db')  # 替换为您的数据库路径
        cursor = conn.cursor()
        
        # 首先备份
        cursor.execute("CREATE TABLE IF NOT EXISTS resident_backup AS SELECT * FROM resident")
        
        # 获取所有需要更新的居民记录
        cursor.execute("SELECT id, name, address FROM resident WHERE address LIKE '社区%-%'")
        residents = cursor.fetchall()
        
        updated_count = 0
        
        for resident_id, name, old_address in residents:
            # 转换地址格式：从"社区x-xxx"到"x号楼-xxx"
            # 使用正则表达式提取数字部分
            match = re.search(r'社区(\d+)-(\d+)', old_address)
            if match:
                building_num = match.group(1)  # 楼号
                room_num = match.group(2)      # 房间号
                new_address = f"{building_num}号楼-{room_num}"
                
                # 更新数据库
                cursor.execute(
                    "UPDATE resident SET address = ? WHERE id = ?",
                    (new_address, resident_id)
                )
                
                print(f"✅ 更新成功: {name} | {old_address} -> {new_address}")
                updated_count += 1
            else:
                print(f"⚠️ 地址格式不匹配: {old_address}")
        
        # 提交事务
        conn.commit()
        print(f"\n🎉 更新完成: 共更新 {updated_count} 条记录")
        
    except Exception as e:
        print(f"❌ 更新失败: {e}")
        conn.rollback()
    finally:
        conn.close()

def fix_single_resident_address():
    """修正单个居民的地址信息"""
    import sqlite3
    print("错误信息：")
    error = input()
    print("新地址：")
    new_address = input()
    try:
        conn = sqlite3.connect('data\smart_community.db')  # 替换为您的数据库路径
        cursor = conn.cursor()
        
        # 查找需要修正的记录 - 使用参数化查询
        cursor.execute(
            "SELECT id, name FROM resident WHERE address = ?", 
            (error,)  # 注意这里要用元组
        )
        resident = cursor.fetchone()
        
        if resident:
            resident_id, name = resident
            
            # 更新记录
            cursor.execute(
                "UPDATE resident SET address = ? WHERE id = ?",
                (new_address, resident_id)
            )
            
            conn.commit()
            print(f"✅ 成功更新: {name} 的地址从 '{error}' 改为 '{new_address}'")
        else:
            print(f"❌ 未找到地址为 '{error}' 的居民记录")
            
    except Exception as e:
        print(f"❌ 更新失败: {e}")
        conn.rollback()
    finally:
        conn.close()

# 运行更新函数
update_resident_addresses()
fix_single_resident_address()