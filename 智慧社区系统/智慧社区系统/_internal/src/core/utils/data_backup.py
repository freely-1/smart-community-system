import os
import shutil
import datetime
from pathlib import Path
import sys

# 添加项目根目录到路径
current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
project_root = os.path.dirname(current_dir)
sys.path.insert(0, project_root)

from src.core.resident_management.db_connection import DBConnection

class DataBackup:
    """数据备份与恢复工具类：针对 SQLite 数据库文件（实训中数据丢失的核心解决方案）"""

    def __init__(self, db_path: str = None):
        """
        初始化备份工具（自动查找正确的数据库路径）
        :param db_path: SQLite 数据库文件路径（如果为None，自动查找项目中的数据库）
        """
        if db_path is None:
            # 自动查找数据库文件
            db_path = self._find_database_file()
        
        self.db_path = Path(db_path)
        print(f"📂 数据库文件路径: {self.db_path}")
        print(f"📂 文件是否存在: {self.db_path.exists()}")
        
        # 备份目录：项目根目录/backup（自动创建，无需同学手动新建）
        self.backup_dir = Path("backup")
        self.backup_dir.mkdir(exist_ok=True) # exist_ok=True：目录已存在时不报错
    
    def _find_database_file(self):
        """查找项目中的数据库文件"""
        possible_paths = [
            # 项目根目录
            "smart_community.db",
            "community.db",
            # data目录
            "data/smart_community.db",
            "data/community.db",
            # 相对路径
            "../data/smart_community.db",
            "../data/community.db",
            # 绝对路径（根据项目结构）
            os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), 
                        "data", "smart_community.db"),
            os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), 
                        "data", "community.db"),
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                print(f"✅ 找到数据库文件: {path}")
                return path
        
        # 如果都没找到，返回默认路径
        default_path = "data/smart_community.db"
        print(f"⚠️ 未找到现有数据库，使用默认路径: {default_path}")
        return default_path

    def _get_backup_filename(self) -> str:
        """生成备份文件名：含时间戳，便于实训中区分不同备份（如"community_20240820_153000.db") """
        now = datetime.datetime.now()
        time_str = now.strftime("%Y%m%d_%H%M%S") # 格式：年月日_时分秒
        return f"smart_community_{time_str}.db"

    def backup(self) -> str:
        """
        执行数据备份：复制数据库文件到备份目录（核心函数，实训中需频繁使用）
        :return: 备份文件路径（便于提示同学备份位置）
        :raises FileNotFoundError: 数据库文件不存在时抛出（给同学明确排错方向）
        """
        # 1. 检查数据库文件是否存在（SQLite 数据库文件缺失时无法备份）
        if not self.db_path.exists():
            raise FileNotFoundError(f"数据库文件不存在: {self.db_path}\n（解决方案：1.确认项目data目录是否有 smart_community.db；2.运行 main.py 初始化数据库）")

        # 2. 生成备份文件路径（确保每个备份文件名唯一，避免覆盖）
        backup_filename = self._get_backup_filename()
        backup_path = self.backup_dir / backup_filename

        # 3. 复制数据库文件（shutil.copy2：保留文件元数据，比 copy 更安全）
        # 注意：SQLite 数据库文件被占用时（如系统运行中），复制可能失败，需先关闭系统
        shutil.copy2(self.db_path, backup_path)
        print(f"✅ 数据备份成功: {backup_path}（备份目录：项目根目录/backup）")
        return str(backup_path)

    def restore(self, backup_file: str) -> bool:
        """
        执行数据恢复：用备份文件覆盖当前数据库（实训中数据丢失的核心恢复手段）
        :param backup_file: 备份文件路径（需在 backup 目录，避免恢复无关文件）
        :return: 恢复成功返回 True
        :raises Exception: 备份文件不存在/非备份目录文件时抛出（保护数据安全）
        """
        backup_path = Path(backup_file)
        # 1. 检查备份文件是否存在（避免恢复不存在的文件）
        if not backup_path.exists():
            raise Exception(f"备份文件不存在: {backup_file}\n（解决方案：检查 backup 目录是否有该文件）")

        # 2. 检查备份文件是否在备份目录（避免同学误恢复其他目录的.db 文件，导致数据混乱）
        if backup_path.parent != self.backup_dir:
            raise Exception(f"仅允许恢复{self.backup_dir}目录下的备份文件（当前文件路径：{backup_file}）")

        # 3. 关闭所有数据库连接（关键步骤！SQLite 文件被占用时无法覆盖，必须先释放）
        DBConnection.close_all_connections()

        # 4. 覆盖当前数据库文件（用备份文件替换现有文件，恢复数据）
        shutil.copy2(backup_path, self.db_path)
        print(f"✅ 数据恢复成功：用{backup_file}覆盖{self.db_path}（恢复后需重启系统生效）")
        return True

    def list_backups(self) -> list:
        """列出所有备份文件（按创建时间倒序，最新备份在前，便于同学选择）"""
        # 筛选备份目录下的.db 文件
        backup_files = []
        for file in self.backup_dir.glob("*.db"):
            backup_files.append(str(file))
        
        # 按创建时间倒序（最新备份在前，同学无需翻找）
        backup_files.sort(key=lambda x: os.path.getctime(x), reverse=True)
        return backup_files