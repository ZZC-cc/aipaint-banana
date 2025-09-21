import os
import yaml
import copy
import logging

logger = logging.getLogger(__name__)

class ConfigManager:
    """配置管理类，负责加载和保存配置"""
    
    _instance = None
    
    @classmethod
    def get_instance(cls):
        """获取单例实例"""
        if cls._instance is None:
            cls._instance = ConfigManager()
        return cls._instance
    
    def __init__(self, config_path='config.yaml'):
        """初始化配置管理器
        
        Args:
            config_path: 配置文件路径
        """
        self.config_path = config_path
        self.config = self._load_config()
        
        # 用户配置覆盖
        self.user_config = {}
    
    def _load_config(self):
        """加载配置文件
        
        Returns:
            dict: 配置字典
        """
        # 检查配置文件是否存在
        if not os.path.exists(self.config_path):
            # 创建默认配置
            default_config = {
                'api': {
                    'image_generation': {
                        'api_key': '',
                        'base_url': 'https://api.gpt.ge',
                        'model': 'nano-banana'
                    },
                    'text_ai': {
                        'api_key': '',
                        'base_url': 'https://ark.cn-beijing.volces.com/api/v3',
                        'model': 'deepseek-v3-250324'
                    }
                },
                'storage': {
                    'tos': {
                        'access_key': '',
                        'secret_key': '',
                        'endpoint': 'tos-cn-beijing.volces.com',
                        'region': 'cn-beijing',
                        'bucket_name': ''
                    }
                },
                'generation': {
                    'default_count': 1,
                    'max_count': 4
                },
                'ui': {
                    'language': 'zh_CN',
                    'theme': 'light'
                },
                'system': {
                    'temp_file_max_age': 24
                }
            }
            
            # 保存默认配置
            try:
                with open(self.config_path, 'w', encoding='utf-8') as f:
                    yaml.dump(default_config, f, allow_unicode=True, default_flow_style=False)
            except Exception as e:
                print(f"创建默认配置文件出错: {e}")
            
            return default_config
        
        # 加载配置文件
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            return config or {}
        except Exception as e:
            print(f"加载配置文件出错: {e}")
            return {}
    
    def save_config(self):
        """保存配置到文件"""
        # 备份原配置文件
        if os.path.exists(self.config_path):
            backup_path = f"{self.config_path}.bak"
            try:
                import shutil
                shutil.copy2(self.config_path, backup_path)
            except Exception as e:
                print(f"备份配置文件出错: {e}")
            
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, allow_unicode=True, default_flow_style=False)
        except Exception as e:
            print(f"保存配置文件出错: {e}")
    
    def get_config(self, section=None):
        """获取配置
        
        Args:
            section: 配置节名称，如果为None则返回全部配置
            
        Returns:
            dict: 配置字典
        """
        if section is None:
            # 合并用户配置和系统配置
            result = copy.deepcopy(self.config)
            self._merge_configs(result, self.user_config)
            return result
        
        # 首先检查用户配置
        sections = section.split('.')
        user_result = self.user_config
        found_in_user = True
        
        for s in sections:
            if isinstance(user_result, dict) and s in user_result:
                user_result = user_result[s]
            else:
                found_in_user = False
                break
        
        if found_in_user:
            return user_result
        
        # 检查系统配置
        result = self.config
        
        for s in sections:
            if isinstance(result, dict) and s in result:
                result = result[s]
            else:
                return None
                
        return result
    
    def _merge_configs(self, target, source):
        """合并配置
        
        Args:
            target: 目标配置
            source: 源配置
        """
        for key, value in source.items():
            if isinstance(value, dict) and key in target and isinstance(target[key], dict):
                self._merge_configs(target[key], value)
            else:
                target[key] = value
    
    def set_config(self, section, value):
        """设置配置
        
        Args:
            section: 配置节路径，例如 'api.image_generation.api_key'
            value: 配置值
        """
        sections = section.split('.')
        config = self.config
        
        # 遍历路径的所有节点，除了最后一个
        for i, s in enumerate(sections[:-1]):
            if s not in config:
                config[s] = {}
            config = config[s]
        
        # 设置最后一个节点的值
        config[sections[-1]] = value
        
        # 保存配置
        self.save_config()
    
    def set_user_config(self, key, value):
        """设置用户配置
        
        Args:
            key: 配置键，使用点号分隔层级，如'api.key'
            value: 配置值
        """
        # 使用点号分隔层级
        keys = key.split('.')
        
        # 如果只有一个键，直接设置
        if len(keys) == 1:
            self.user_config[key] = value
            return
        
        # 创建嵌套字典
        current = self.user_config
        for k in keys[:-1]:
            if k not in current or not isinstance(current[k], dict):
                current[k] = {}
            current = current[k]
        
        # 设置最后一个键的值
        current[keys[-1]] = value
    
    def clear_user_config(self):
        """清除用户配置"""
        self.user_config = {}