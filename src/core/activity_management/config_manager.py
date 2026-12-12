# src/core/activity_management/config_manager.py
import json
import os
from datetime import datetime
from typing import Optional

class ActivityConfigManager:
    """活动配置管理器 - 用于存储创建时间等配置"""
    
    def __init__(self, config_file: str = "config/activity_config.json"):
        self.config_file = config_file
        self.config = self._load_config()
    
    def _load_config(self) -> dict:
        """加载配置文件"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_config(self):
        """保存配置文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存配置文件失败: {e}")
    
    def get_first_open_time(self) -> datetime:
        """获取第一次打开程序的时间，如果没有则设置当前时间"""
        if 'first_open_time' not in self.config:
            # 第一次打开，设置当前时间为第一次打开时间
            first_time = datetime.now()
            self.config['first_open_time'] = first_time.isoformat()
            self._save_config()
            return first_time
        else:
            # 返回之前存储的时间
            return datetime.fromisoformat(self.config['first_open_time'])
    
    def update_activity_created_time(self, activity_no: str, created_time: datetime):
        """更新活动的创建时间"""
        if 'activities' not in self.config:
            self.config['activities'] = {}
        
        self.config['activities'][activity_no] = created_time.isoformat()
        self._save_config()
    
    def get_activity_created_time(self, activity_no: str) -> Optional[datetime]:
        """获取活动的创建时间"""
        if 'activities' in self.config and activity_no in self.config['activities']:
            return datetime.fromisoformat(self.config['activities'][activity_no])
        return None