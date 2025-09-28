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
        # 解析配置文件路径（兼容PyInstaller打包环境）
        self.config_path = self._resolve_config_path(config_path)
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
                'project': {
                    'name': 'AIPaint Banana',
                    'version': '1.0.0',
                    'description': 'AI绘画工具'
                },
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

    def _resolve_config_path(self, config_path: str) -> str:
        """解析配置文件路径，支持打包环境与环境变量覆盖

        优先级（从高到低）：
        1. 环境变量 CONFIG_PATH 指定的绝对/相对路径
        2. 传入的 config_path 参数（绝对路径或相对路径）
        3. 可执行文件同级目录中的 config.yaml（适配 PyInstaller --onefile）
        4. 资源解包目录（sys._MEIPASS）中的 config.yaml
        5. 当前工作目录下的 config.yaml（开发环境）
        """
        try:
            # 1) 环境变量覆盖
            env_path = os.environ.get('CONFIG_PATH')
            if env_path and os.path.exists(env_path):
                return env_path

            # 2) 检查传入的 config_path 参数
            if config_path and os.path.exists(config_path):
                return config_path
            
            # 如果是相对路径，尝试在当前工作目录下查找
            if config_path and not os.path.isabs(config_path):
                abs_path = os.path.join(os.getcwd(), config_path)
                if os.path.exists(abs_path):
                    return abs_path

            # 3) 可执行文件目录（打包后）
            exe_dir = None
            try:
                import sys
                if getattr(sys, 'frozen', False):  # PyInstaller onefile
                    exe_dir = os.path.dirname(sys.executable)
                else:
                    exe_dir = os.path.dirname(os.path.abspath(__file__))
            except Exception:
                exe_dir = os.getcwd()

            candidate_paths = []
            if exe_dir:
                candidate_paths.append(os.path.join(exe_dir, 'config.yaml'))

            # 4) PyInstaller 临时解包目录
            try:
                import sys
                if hasattr(sys, '_MEIPASS'):
                    candidate_paths.append(os.path.join(sys._MEIPASS, 'config.yaml'))
            except Exception:
                pass

            # 5) 当前工作目录
            candidate_paths.append(os.path.join(os.getcwd(), 'config.yaml'))

            for p in candidate_paths:
                if os.path.exists(p):
                    return p

            # 默认返回传入名称（由后续逻辑创建默认配置）
            return config_path
        except Exception:
            return config_path
    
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