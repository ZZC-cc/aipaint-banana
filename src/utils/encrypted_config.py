import os
import yaml
import copy
import logging
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

logger = logging.getLogger(__name__)

class EncryptedConfigManager:
    """加密配置管理类，负责加密存储和加载配置"""
    
    _instance = None
    
    @classmethod
    def get_instance(cls):
        """获取单例实例"""
        if cls._instance is None:
            cls._instance = EncryptedConfigManager()
        return cls._instance
    
    def __init__(self, config_path='config.enc', key_path='config.key'):
        """初始化加密配置管理器
        
        Args:
            config_path: 加密配置文件路径
            key_path: 加密密钥文件路径
        """
        self.config_path = self._resolve_config_path(config_path)
        self.key_path = self._resolve_config_path(key_path)
        self.fernet = None
        
        # 初始化加密密钥
        self._init_encryption_key()
        
        # 加载配置
        self.config = self._load_config()
        
        # 用户配置覆盖
        self.user_config = {}
    
    def _init_encryption_key(self):
        """初始化加密密钥"""
        # 尝试从密钥文件加载
        if os.path.exists(self.key_path):
            try:
                with open(self.key_path, 'rb') as f:
                    key = f.read()
                self.fernet = Fernet(key)
                return
            except Exception as e:
                logger.warning(f"加载加密密钥失败: {e}")
        
        # 生成新密钥
        key = Fernet.generate_key()
        self.fernet = Fernet(key)
        
        # 保存密钥文件
        try:
            with open(self.key_path, 'wb') as f:
                f.write(key)
            # 设置密钥文件权限（仅限当前用户访问）
            if os.name == 'posix':  # Unix/Linux/Mac
                os.chmod(self.key_path, 0o600)
        except Exception as e:
            logger.error(f"保存加密密钥失败: {e}")
    
    def _load_config(self):
        """加载加密配置文件
        
        Returns:
            dict: 配置字典
        """
        # 检查加密配置文件是否存在
        if not os.path.exists(self.config_path):
            # 创建默认配置
            default_config = self._get_default_config()
            
            # 加密并保存默认配置
            self._save_encrypted_config(default_config)
            
            return default_config
        
        # 加载加密配置文件
        try:
            with open(self.config_path, 'rb') as f:
                encrypted_data = f.read()
            
            # 解密数据
            decrypted_data = self.fernet.decrypt(encrypted_data)
            
            # 解析YAML配置
            config = yaml.safe_load(decrypted_data.decode('utf-8'))
            return config or {}
        except Exception as e:
            logger.error(f"加载加密配置文件出错: {e}")
            # 返回默认配置
            return self._get_default_config()
    
    def _save_encrypted_config(self, config):
        """保存加密配置到文件"""
        try:
            # 将配置转换为YAML字符串
            config_yaml = yaml.dump(config, allow_unicode=True, default_flow_style=False)
            
            # 加密数据
            encrypted_data = self.fernet.encrypt(config_yaml.encode('utf-8'))
            
            # 保存加密文件
            with open(self.config_path, 'wb') as f:
                f.write(encrypted_data)
                
            logger.info("加密配置文件已保存")
        except Exception as e:
            logger.error(f"保存加密配置文件出错: {e}")
    
    def _get_default_config(self):
        """获取默认配置"""
        return {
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
    
    def _resolve_config_path(self, config_path: str) -> str:
        """解析配置文件路径，支持打包环境与环境变量覆盖

        优先级（从高到低）：
        1. 环境变量 CONFIG_PATH 指定的绝对/相对路径
        2. 传入的 config_path 参数（绝对路径或相对路径）
        3. 可执行文件同级目录中的文件（适配 PyInstaller --onefile）
        4. 资源解包目录（sys._MEIPASS）中的文件
        5. 当前工作目录下的文件（开发环境）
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
                candidate_paths.append(os.path.join(exe_dir, config_path))

            # 4) PyInstaller 临时解包目录
            try:
                import sys
                if hasattr(sys, '_MEIPASS'):
                    candidate_paths.append(os.path.join(sys._MEIPASS, config_path))
            except Exception:
                pass

            # 5) 当前工作目录
            candidate_paths.append(os.path.join(os.getcwd(), config_path))

            for p in candidate_paths:
                if os.path.exists(p):
                    return p

            # 默认返回传入名称（由后续逻辑创建默认配置）
            return config_path
        except Exception:
            return config_path
    
    def save_config(self):
        """保存配置到加密文件"""
        # 备份原配置文件
        if os.path.exists(self.config_path):
            backup_path = f"{self.config_path}.bak"
            try:
                import shutil
                shutil.copy2(self.config_path, backup_path)
            except Exception as e:
                logger.error(f"备份配置文件出错: {e}")
        
        # 保存加密配置
        self._save_encrypted_config(self.config)
    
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
        system_result = self.config
        found_in_system = True
        
        for s in sections:
            if isinstance(system_result, dict) and s in system_result:
                system_result = system_result[s]
            else:
                found_in_system = False
                break
        
        if found_in_system:
            return system_result
        
        return None
    
    def set_config(self, section, value):
        """设置配置值
        
        Args:
            section: 配置节名称（支持点分隔符）
            value: 配置值
        """
        sections = section.split('.')
        target = self.user_config
        
        # 创建嵌套字典结构
        for s in sections[:-1]:
            if s not in target:
                target[s] = {}
            target = target[s]
        
        # 设置最终值
        target[sections[-1]] = value
    
    def _merge_configs(self, base, override):
        """递归合并配置字典"""
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._merge_configs(base[key], value)
            else:
                base[key] = value

# 兼容性包装器，可以逐步替换现有代码
class ConfigManager(EncryptedConfigManager):
    """兼容性配置管理器，继承自加密配置管理器"""
    
    def __init__(self, config_path='config.yaml'):
        # 将.yaml路径转换为.enc路径
        if config_path.endswith('.yaml'):
            config_path = config_path.replace('.yaml', '.enc')
        
        super().__init__(config_path)

# 工具函数：将现有明文配置转换为加密配置
def convert_to_encrypted_config(source_path='config.yaml', target_path='config.enc'):
    """将明文配置文件转换为加密配置
    
    Args:
        source_path: 源配置文件路径
        target_path: 目标加密配置文件路径
    """
    try:
        # 加载现有配置
        if os.path.exists(source_path):
            with open(source_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
        else:
            logger.warning(f"源配置文件不存在: {source_path}")
            return False
        
        # 创建加密配置管理器
        encrypted_manager = EncryptedConfigManager(target_path)
        
        # 更新配置
        encrypted_manager.config = config
        
        # 保存加密配置
        encrypted_manager.save_config()
        
        logger.info(f"配置文件已成功转换为加密格式: {target_path}")
        return True
        
    except Exception as e:
        logger.error(f"转换配置文件失败: {e}")
        return False