import os
import yaml
import logging
from ..data.prompts import (
    OPTIMIZE_PROMPT_SYSTEM, CREATIVE_IDEAS_SYSTEM, 
    IMAGE_BASED_IDEAS_SYSTEM_SINGLE, IMAGE_BASED_IDEAS_SYSTEM_MULTIPLE,
    ECOMMERCE_IMAGE_SYSTEM, TRANSLATION_SYSTEM, ECOMMERCE_IMAGE_TYPES
)

logger = logging.getLogger(__name__)

class PromptManager:
    """提示词管理器，用于加载和管理提示词配置"""
    
    def __init__(self, config_path=None):
        """初始化提示词管理器
        
        Args:
            config_path: 提示词配置文件路径，默认为config/prompts.yaml
        """
        self.config_path = config_path or os.path.join('config', 'prompts.yaml')
        self.prompts = {}
        self.load_prompts()
    
    def load_prompts(self):
        """加载提示词配置"""
        try:
            # 确保配置目录存在
            config_dir = os.path.dirname(self.config_path)
            if not os.path.exists(config_dir):
                os.makedirs(config_dir)
            
            # 如果配置文件不存在，创建默认配置
            if not os.path.exists(self.config_path):
                self.create_default_config()
            
            # 加载配置
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.prompts = yaml.safe_load(f)
            
            logger.info(f"已加载提示词配置: {self.config_path}")
        except Exception as e:
            logger.error(f"加载提示词配置失败: {str(e)}")
            # 使用默认配置
            self.prompts = self.get_default_prompts()
    
    def create_default_config(self):
        """创建默认提示词配置文件"""
        try:
            # 确保配置目录存在
            config_dir = os.path.dirname(self.config_path)
            if not os.path.exists(config_dir):
                os.makedirs(config_dir)
            
            # 写入默认配置
            with open(self.config_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.get_default_prompts(), f, allow_unicode=True, default_flow_style=False)
            
            logger.info(f"已创建默认提示词配置: {self.config_path}")
        except Exception as e:
            logger.error(f"创建默认提示词配置失败: {str(e)}")
    
    def get_default_prompts(self):
        """获取默认提示词配置"""
        return {
            'optimize_prompt_system': OPTIMIZE_PROMPT_SYSTEM,
            'creative_ideas_system': CREATIVE_IDEAS_SYSTEM,
            'image_based_ideas_system_single': IMAGE_BASED_IDEAS_SYSTEM_SINGLE,
            'image_based_ideas_system_multiple': IMAGE_BASED_IDEAS_SYSTEM_MULTIPLE,
            'ecommerce_image_system': ECOMMERCE_IMAGE_SYSTEM,
            'ecommerce_image_types': ECOMMERCE_IMAGE_TYPES,
            'translation_system': TRANSLATION_SYSTEM
        }
    
    def get_prompt(self, key, default=None):
        """获取提示词
        
        Args:
            key: 提示词键名
            default: 默认值
            
        Returns:
            str: 提示词
        """
        return self.prompts.get(key, default)
    
    def get_ecommerce_type_description(self, type_name):
        """获取电商图片类型描述
        
        Args:
            type_name: 电商图片类型名称
            
        Returns:
            str: 电商图片类型描述
        """
        ecommerce_types = self.prompts.get('ecommerce_image_types', {})
        return ecommerce_types.get(type_name, '')
