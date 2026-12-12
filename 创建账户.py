# create_all_resident_accounts_fixed.py
import sqlite3
import hashlib
from datetime import datetime

# 数据库路径
db_path = 'data/smart_community.db'

def create_all_resident_accounts():
    """为所有居民创建登录账号（正确的版本）"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 1. 获取所有居民
        cursor.execute("SELECT id_card, name FROM resident ORDER BY id")
        all_residents = cursor.fetchall()
        total = len(all_residents)
        
        print(f"👥 共找到 {total} 个居民")
        
        # 2. 批量创建账号
        created = 0
        skipped = 0
        errors = 0
        
        print("🔄 开始创建居民登录账号...")
        
        for i, (id_card, name) in enumerate(all_residents, 1):
            try:
                # 显示进度
                if i % 100 == 0 or i == total:
                    print(f"📊 处理进度: {i}/{total} ({i/total*100:.1f}%)")
                
                # 检查是否已存在账号（通过id_card或username）
                cursor.execute("SELECT user_id FROM user_auth WHERE id_card = ? OR username = ?", 
                             (id_card, id_card))
                if cursor.fetchone():
                    skipped += 1
                    continue
                
                # 生成密码（使用身份证后6位）
                password = id_card[-6:] if len(id_card) >= 6 else "123456"
                
                # 注意：根据表结构，需要检查密码加密方式
                # 从示例数据看，admin的密码是'Admin123'（明文）
                # user_6789的密码是'User6789'（明文）
                # 所以这里不需要加密，直接存储明文
                
                # 当前时间
                create_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                # 插入账号（包含所有必要字段）
                cursor.execute(
                    "INSERT INTO user_auth (id_card, username, password, role, create_time) VALUES (?, ?, ?, ?, ?)",
                    (id_card, id_card, password, "resident", create_time)
                )
                
                created += 1
                
                # 每50个显示一次详细信息
                if created <= 50 or created % 100 == 0:
                    print(f"  ✅ {created}. {name}: 用户={id_card}, 密码={password}")
                
            except Exception as e:
                errors += 1
                if errors <= 10:  # 只显示前10个错误
                    print(f"  ❌ 错误 {errors}: {name} ({id_card}) - {str(e)[:50]}...")
        
        # 3. 提交事务
        conn.commit()
        
        # 4. 显示统计结果
        print(f"\n{'='*60}")
        print(f"📊 批量创建完成！")
        print(f"{'='*60}")
        print(f"✅ 成功创建: {created} 个新账号")
        print(f"ℹ️  跳过: {skipped} 个已有账号")
        print(f"❌ 失败: {errors} 个")
        print(f"{'='*60}")
        
        # 5. 显示示例账号
        print(f"\n📝 居民登录方式：")
        print(f"   用户名：居民身份证号")
        print(f"   密码：身份证后6位")
        print(f"\n🔐 示例账号（前5个）：")
        
        cursor.execute("""
            SELECT u.username, u.password, r.name, r.address 
            FROM user_auth u 
            LEFT JOIN resident r ON u.id_card = r.id_card 
            WHERE u.role = 'resident' 
            ORDER BY u.user_id DESC 
            LIMIT 5
        """)
        
        examples = cursor.fetchall()
        for i, (username, password, name, address) in enumerate(examples, 1):
            print(f"{i}. 姓名: {name or '未知'}")
            print(f"   用户名: {username}")
            print(f"   密码: {password}")
            print(f"   住址: {address or '未知'}")
            print()
        
        # 6. 检查user_6789账号
        print(f"\n🔍 检查现有测试账号：")
        cursor.execute("SELECT id_card, username, password, role FROM user_auth WHERE username = 'user_6789'")
        test_account = cursor.fetchone()
        if test_account:
            id_card, username, password, role = test_account
            print(f"   测试账号: {username}")
            print(f"   身份证: {id_card}")
            print(f"   密码: {password}")
            print(f"   角色: {role}")
            print(f"   💡 提示：您可以用 user_6789/User6789 登录")
        
    except Exception as e:
        print(f"❌ 批量创建失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()

if __name__ == "__main__":
    create_all_resident_accounts()