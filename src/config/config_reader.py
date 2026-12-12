import configparser
import os
from typing import Dict, Any

class ConfigReader:
    """配置读取类 - 单元一新增"""
    
    _config = None
    
    @classmethod
    def get_config(cls) -> Dict[str, Any]:
        if cls._config is None:
            cls._load_config()
        return cls._config
    
    @classmethod
    def _load_config(cls):
        """加载配置文件"""
        config = configparser.ConfigParser()
        
        # 配置文件路径
        config_file = 'config/app_config.ini'
        
        if not os.path.exists(config_file):
            # 如果配置文件不存在，创建默认配置
            cls._create_default_config(config_file)
        
        config.read(config_file, encoding='utf-8')
        
        cls._config = {
            'DB_CONFIG': {
                'db_path': config.get('DB_CONFIG', 'db_path', fallback='data'),
                'db_name': config.get('DB_CONFIG', 'db_name', fallback='smart_community.db'),
                'db_full_path': os.path.join(
                    config.get('DB_CONFIG', 'db_path', fallback='data'),
                    config.get('DB_CONFIG', 'db_name', fallback='smart_community.db')
                )
            }
        }
    
    @classmethod
    def _create_default_config(cls, config_file: str):
        """创建默认配置文件"""
        os.makedirs(os.path.dirname(config_file), exist_ok=True)
        
        config = configparser.ConfigParser()
        config['DB_CONFIG'] = {
            'db_path': 'data',
            'db_name': 'smart_community.db'
        }
        
        with open(config_file, 'w', encoding='utf-8') as f:
            config.write(f)
        print(f"✅ 已创建默认配置文件: {config_file}")

# 测试配置读取
if __name__ == "__main__":
    config = ConfigReader.get_config()
    print("数据库配置:", config['DB_CONFIG'])