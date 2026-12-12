import sqlite3
import os
from typing import Optional, Any
import sys

# 添加项目根目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.join(current_dir, '../../..')
sys.path.insert(0, project_root)

from src.config.config_reader import ConfigReader
from src.core.exceptions import DatabaseError

class DBConnection:
    """
    数据库连接管理类 - 采用DAL(数据访问层)模式
    核心功能：封装连接创建/关闭，上下文管理器保障资源安全
    """
    
    def __init__(self, db_path: Optional[str] = None):
        # 从配置读取数据库路径，避免硬编码
        if db_path is None:
            config = ConfigReader.get_config()
            self.db_path = config['DB_CONFIG']['db_full_path']
        else:
            self.db_path = db_path
            
        self._ensure_db_dir_exists()
        self.conn: Optional[sqlite3.Connection] = None
        self.cursor: Optional[sqlite3.Cursor] = None
    
    def _ensure_db_dir_exists(self) -> None:
        """确保数据库所在目录存在"""
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)
            print(f"✅ 自动创建数据库目录：{db_dir}")
    
    def __enter__(self) -> "DBConnection":
        """
        上下文管理器进入：创建连接、获取游标
        使用with语句确保资源安全：连接异常时自动回滚，无论成败均关闭连接
        """
        try:
            # 创建数据库连接
            self.conn = sqlite3.connect(
                database=self.db_path,
                check_same_thread=False  # 支持多线程操作
            )
            # 设置行工厂，查询结果转为字典格式
            self.conn.row_factory = sqlite3.Row
            self.cursor = self.conn.cursor()
            
            # 启用外键约束和优化设置
            self.cursor.execute("PRAGMA foreign_keys = ON")
            self.cursor.execute("PRAGMA journal_mode = WAL")  # 写前日志，提高并发
            self.cursor.execute("PRAGMA synchronous = NORMAL")  # 平衡性能和数据安全
            
            return self
            
        except sqlite3.Error as e:
            error_msg = f"数据库连接失败：{str(e)}"
            if "unable to open database file" in str(e):
                error_msg += "（请检查数据库文件路径和权限）"
            raise DatabaseError(error_msg) from e
    
    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> bool:
        """
        上下文管理器退出：提交/回滚事务 + 关闭资源
        exc_type：错误类型（None表示无错），exc_val：错误信息
        """
        try:
            if self.conn:
                if exc_type is None:
                    # 无错误则提交事务（保存数据）
                    self.conn.commit()
                else:
                    # 有错误则回滚（取消操作）
                    self.conn.rollback()
        except sqlite3.Error as e:
            raise DatabaseError(f"事务处理失败：{str(e)}") from e
        finally:
            # 无论是否报错，强制关闭游标/连接（资源安全核心）
            if self.cursor:
                self.cursor.close()
            if self.conn:
                self.conn.close()
        
        # 返回False让异常继续传播，True则抑制异常
        return False
    
    def execute(self, sql: str, params: tuple = ()) -> sqlite3.Cursor:
        """
        执行SQL语句 - 核心方法
        使用参数化查询防止SQL注入
        """
        if not self.cursor:
            raise DatabaseError("数据库连接未就绪！需通过with DBConnection() as db:调用")
        
        # 参数类型验证
        if not isinstance(params, tuple):
            raise DatabaseError(f"SQL参数必须是元组，当前类型：{type(params)}")
        
        try:
            self.cursor.execute(sql, params)
            return self.cursor
        except sqlite3.Error as e:
            # 明确错误信息，便于排查
            error_msg = f"SQL执行失败：{str(e)}"
            if "no such table" in str(e):
                error_msg += "（表不存在，请先初始化数据库）"
            elif "UNIQUE constraint failed" in str(e):
                error_msg += "（数据重复，违反唯一约束）"
            raise DatabaseError(error_msg) from e
    
    def executemany(self, sql: str, params_list: list) -> sqlite3.Cursor:
        """批量执行SQL语句"""
        if not self.cursor:
            raise DatabaseError("数据库连接未就绪")
        
        try:
            self.cursor.executemany(sql, params_list)
            return self.cursor
        except sqlite3.Error as e:
            raise DatabaseError(f"批量SQL执行失败: {str(e)}") from e
    
    def fetchone(self) -> Optional[sqlite3.Row]:
        """获取单条结果"""
        if not self.cursor:
            raise DatabaseError("数据库连接未就绪")
        return self.cursor.fetchone()
    
    def fetchall(self) -> list:
        """获取所有结果"""
        if not self.cursor:
            raise DatabaseError("数据库连接未就绪")
        return self.cursor.fetchall()
    
    @property
    def rowcount(self) -> int:
        """获取受影响的行数"""
        if not self.cursor:
            return 0
        return self.cursor.rowcount

# 数据库初始化函数
def initialize_database():
    """初始化数据库表结构"""
    from src.core.resident_management.db_schema import (
        create_resident_table, 
        create_update_time_trigger
    )
    
    try:
        with DBConnection() as db:
            # 创建居民表
            db.execute(create_resident_table())
            print("✅ 居民表创建成功")
            
            # 创建更新时间触发器
            db.execute(create_update_time_trigger())
            print("✅ 更新时间触发器创建成功")
            
    except DatabaseError as e:
        print(f"❌ 数据库初始化失败: {e}")
        raise

# 测试数据库连接
if __name__ == "__main__":
    try:
        print("测试数据库连接...")
        with DBConnection() as db:
            print("✅ 数据库连接成功")
            
            # 测试建表
            initialize_database()
            
            # 测试插入数据
            test_sql = """
            INSERT INTO resident (name, id_card, address) 
            VALUES (?, ?, ?)
            """
            db.execute(test_sql, ("测试用户", "452225197103040052", "测试地址"))
            print("✅ 测试数据插入成功")
            
            # 测试查询数据
            db.execute("SELECT * FROM resident WHERE name = ?", ("测试用户",))
            result = db.fetchone()
            if result:
                print(f"✅ 查询成功: {dict(result)}")
            
            # 清理测试数据
            db.execute("DELETE FROM resident WHERE name = ?", ("测试用户",))
            print("✅ 测试数据清理成功")
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()