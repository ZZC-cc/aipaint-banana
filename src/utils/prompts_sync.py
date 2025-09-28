#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
提示词同步工具
从数据库同步提示词到prompts.py文件
"""

import os
import logging
from .db_utils import DatabaseManager

logger = logging.getLogger(__name__)

class PromptsSync:
    """提示词同步类"""
    
    def __init__(self):
        """初始化提示词同步器"""
        self.db_manager = DatabaseManager.get_instance()
        self.prompts_file_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'prompts.py')
    
    def sync_prompts_from_database(self):
        """从数据库同步提示词到prompts.py文件
        
        Returns:
            bool: 是否同步成功
        """
        try:
            if not self.db_manager.get_connection():
                logger.error("数据库连接失败，无法同步提示词")
                return False
            
            # 获取所有提示词
            prompts = self.db_manager.get_all_prompts()
            if not prompts:
                logger.warning("数据库中没有找到提示词，跳过同步")
                return True
            
            # 生成新的prompts.py文件内容
            file_content = self._generate_prompts_file_content(prompts)
            
            # 备份原文件
            self._backup_original_file()
            
            # 写入新文件
            with open(self.prompts_file_path, 'w', encoding='utf-8') as f:
                f.write(file_content)
            
            logger.info(f"提示词同步成功，共同步 {len(prompts)} 条记录")
            return True
            
        except Exception as e:
            logger.error(f"同步提示词失败: {str(e)}")
            return False
        finally:
            self.db_manager.close_connection()
    
    def _backup_original_file(self):
        """备份原始prompts.py文件"""
        try:
            if os.path.exists(self.prompts_file_path):
                backup_path = self.prompts_file_path + '.backup'
                with open(self.prompts_file_path, 'r', encoding='utf-8') as src:
                    with open(backup_path, 'w', encoding='utf-8') as dst:
                        dst.write(src.read())
                logger.info(f"原文件已备份到: {backup_path}")
        except Exception as e:
            logger.warning(f"备份原文件失败: {str(e)}")
    
    def _generate_prompts_file_content(self, prompts):
        """生成prompts.py文件内容
        
        Args:
            prompts: 提示词列表
            
        Returns:
            str: 文件内容
        """
        # 按类型分组提示词
        system_prompts = {}
        user_prompts = {}
        ecommerce_types = {}
        
        for prompt in prompts:
            prompt_type = prompt['prompt_type']
            prompt_key = prompt['prompt_key']
            content = prompt['prompt_content']
            is_system = prompt['is_system']
            
            if is_system:
                system_prompts[prompt_type] = content
            elif prompt_type == 'user':
                user_prompts[prompt_key] = content
            elif prompt_type == 'ecommerce_types':
                ecommerce_types[prompt_key] = content
        
        # 生成文件内容
        content = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI提示词配置文件
此文件由数据库自动生成，请勿手动修改
如需修改提示词，请通过数据库管理工具或API进行修改
"""

# =============================================================================
# 系统提示词
# =============================================================================

'''
        
        # 添加系统提示词
        for prompt_type, prompt_content in system_prompts.items():
            var_name = self._get_system_prompt_var_name(prompt_type)
            content += f'# {self._get_prompt_description(prompt_type)}的系统提示\n'
            content += f'{var_name} = """{prompt_content}"""\n\n'
        
        # 添加电商图片类型
        if ecommerce_types:
            content += '''# =============================================================================
# 电商图片类型说明
# =============================================================================

ECOMMERCE_IMAGE_TYPES = {
'''
            for type_name, description in ecommerce_types.items():
                content += f'    "{type_name}": "{description}",\n'
            content += '}\n\n'
        
        # 添加用户提示词
        if user_prompts:
            content += '''# =============================================================================
# 用户提示词模板
# =============================================================================

USER_PROMPTS = {
'''
            for prompt_key, content_text in user_prompts.items():
                content += f'    # {self._get_user_prompt_description(prompt_key)}\n'
                content += f'    \'{prompt_key}\': """{content_text}""",\n\n'
            content += '}\n\n'
        
        # 添加工具函数
        content += '''# =============================================================================
# 提示词管理工具函数
# =============================================================================

def get_system_prompt(prompt_type):
    """获取指定类型的系统提示词
    
    Args:
        prompt_type: 提示词类型 ('optimize', 'creative', 'image_single', 'image_multiple', 'ecommerce', 'translation')
        
    Returns:
        str: 系统提示词，如果类型不存在则返回None
    """
    system_prompts = {
'''
        
        for prompt_type in system_prompts.keys():
            var_name = self._get_system_prompt_var_name(prompt_type)
            content += f"        '{prompt_type}': {var_name},\n"
        
        content += '''    }
    return system_prompts.get(prompt_type)

def get_user_prompt(prompt_type, **kwargs):
    """获取指定类型的用户提示词并格式化
    
    Args:
        prompt_type: 提示词类型
        **kwargs: 格式化参数
        
    Returns:
        str: 格式化后的用户提示词，如果类型不存在则返回None
    """
    if prompt_type not in USER_PROMPTS:
        return None
    
    try:
        return USER_PROMPTS[prompt_type].format(**kwargs)
    except KeyError as e:
        print(f"格式化用户提示词时缺少参数: {e}")
        return None

def get_ecommerce_type_description(type_name):
    """获取电商图片类型的详细说明
    
    Args:
        type_name: 电商图片类型名称
        
    Returns:
        str: 类型说明，如果类型不存在则返回None
    """
    return ECOMMERCE_IMAGE_TYPES.get(type_name)

def get_all_ecommerce_types():
    """获取所有电商图片类型
    
    Returns:
        dict: 所有电商图片类型及其说明
    """
    return ECOMMERCE_IMAGE_TYPES.copy()

def validate_prompt_type(prompt_type, is_system=True):
    """验证提示词类型是否有效
    
    Args:
        prompt_type: 提示词类型
        is_system: 是否为系统提示词
        
    Returns:
        bool: 类型是否有效
    """
    if is_system:
        valid_types = ['optimize', 'creative', 'image_single', 'image_multiple', 'ecommerce', 'translation']
    else:
        valid_types = list(USER_PROMPTS.keys())
    
    return prompt_type in valid_types

def get_prompt_info():
    """获取所有提示词类型的信息
    
    Returns:
        dict: 包含所有提示词类型信息的字典
    """
    return {
        'system_prompts': {
'''
        
        for prompt_type in system_prompts.keys():
            description = self._get_prompt_description(prompt_type)
            content += f"            '{prompt_type}': '{description}',\n"
        
        content += '''        },
        'user_prompts': list(USER_PROMPTS.keys()),
        'ecommerce_types': list(ECOMMERCE_IMAGE_TYPES.keys())
    }
'''
        
        return content
    
    def _get_system_prompt_var_name(self, prompt_type):
        """获取系统提示词变量名"""
        var_names = {
            'optimize': 'OPTIMIZE_PROMPT_SYSTEM',
            'creative': 'CREATIVE_IDEAS_SYSTEM',
            'image_single': 'IMAGE_BASED_IDEAS_SYSTEM_SINGLE',
            'image_multiple': 'IMAGE_BASED_IDEAS_SYSTEM_MULTIPLE',
            'ecommerce': 'ECOMMERCE_IMAGE_SYSTEM',
            'translation': 'TRANSLATION_SYSTEM'
        }
        return var_names.get(prompt_type, f'{prompt_type.upper()}_SYSTEM')
    
    def _get_prompt_description(self, prompt_type):
        """获取提示词描述"""
        descriptions = {
            'optimize': 'AI绘画提示词优化专家',
            'creative': '创意艺术顾问',
            'image_single': 'AI艺术顾问（单图）',
            'image_multiple': 'AI艺术创意顾问（多图）',
            'ecommerce': '电商摄影创意专家',
            'translation': '翻译专家'
        }
        return descriptions.get(prompt_type, prompt_type)
    
    def _get_user_prompt_description(self, prompt_key):
        """获取用户提示词描述"""
        descriptions = {
            'optimize_prompt': '优化提示词的用户提示',
            'creative_ideas': '创意建议的用户提示',
            'image_based_single': '单图创意的用户提示',
            'image_based_multiple': '多图创意的用户提示',
            'ecommerce_image': '电商图片创意的用户提示',
            'translate': '翻译的用户提示',
            'translate_with_placeholders': '翻译带占位符的用户提示'
        }
        return descriptions.get(prompt_key, f'{prompt_key}的用户提示')
