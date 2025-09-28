#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
初始化提示词到数据库
将现有的提示词从prompts.py文件导入到数据库中
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.utils.db_utils import DatabaseManager
from src.data.prompts import (
    OPTIMIZE_PROMPT_SYSTEM,
    CREATIVE_IDEAS_SYSTEM,
    IMAGE_BASED_IDEAS_SYSTEM_SINGLE,
    IMAGE_BASED_IDEAS_SYSTEM_MULTIPLE,
    ECOMMERCE_IMAGE_SYSTEM,
    TRANSLATION_SYSTEM,
    USER_PROMPTS,
    ECOMMERCE_IMAGE_TYPES
)

def init_prompts_to_database():
    """将提示词初始化到数据库"""
    print("开始初始化提示词到数据库...")
    
    # 获取数据库管理器
    db_manager = DatabaseManager.get_instance()
    
    if not db_manager.get_connection():
        print("❌ 数据库连接失败，无法初始化提示词")
        return False
    
    try:
        # 系统提示词
        system_prompts = {
            'optimize': OPTIMIZE_PROMPT_SYSTEM,
            'creative': CREATIVE_IDEAS_SYSTEM,
            'image_single': IMAGE_BASED_IDEAS_SYSTEM_SINGLE,
            'image_multiple': IMAGE_BASED_IDEAS_SYSTEM_MULTIPLE,
            'ecommerce': ECOMMERCE_IMAGE_SYSTEM,
            'translation': TRANSLATION_SYSTEM
        }
        
        # 保存系统提示词
        print("📝 保存系统提示词...")
        for prompt_type, content in system_prompts.items():
            success = db_manager.save_prompt(
                prompt_type=prompt_type,
                prompt_key='system',
                prompt_content=content,
                is_system=True,
                version='1.0.0'
            )
            if success:
                print(f"  ✅ {prompt_type} 系统提示词保存成功")
            else:
                print(f"  ❌ {prompt_type} 系统提示词保存失败")
        
        # 用户提示词
        print("📝 保存用户提示词...")
        for prompt_key, content in USER_PROMPTS.items():
            success = db_manager.save_prompt(
                prompt_type='user',
                prompt_key=prompt_key,
                prompt_content=content,
                is_system=False,
                version='1.0.0'
            )
            if success:
                print(f"  ✅ {prompt_key} 用户提示词保存成功")
            else:
                print(f"  ❌ {prompt_key} 用户提示词保存失败")
        
        # 电商图片类型
        print("📝 保存电商图片类型...")
        for type_name, description in ECOMMERCE_IMAGE_TYPES.items():
            success = db_manager.save_prompt(
                prompt_type='ecommerce_types',
                prompt_key=type_name,
                prompt_content=description,
                is_system=False,
                version='1.0.0'
            )
            if success:
                print(f"  ✅ {type_name} 电商类型保存成功")
            else:
                print(f"  ❌ {type_name} 电商类型保存失败")
        
        print("🎉 提示词初始化完成！")
        return True
        
    except Exception as e:
        print(f"❌ 初始化提示词失败: {str(e)}")
        return False
    finally:
        db_manager.close_connection()

def verify_prompts_in_database():
    """验证数据库中的提示词"""
    print("\n🔍 验证数据库中的提示词...")
    
    db_manager = DatabaseManager.get_instance()
    if not db_manager.get_connection():
        print("❌ 数据库连接失败")
        return False
    
    try:
        prompts = db_manager.get_all_prompts()
        print(f"📊 数据库中共有 {len(prompts)} 条提示词记录")
        
        # 按类型统计
        type_count = {}
        for prompt in prompts:
            prompt_type = prompt['prompt_type']
            type_count[prompt_type] = type_count.get(prompt_type, 0) + 1
        
        print("📈 各类型提示词统计:")
        for prompt_type, count in type_count.items():
            print(f"  - {prompt_type}: {count} 条")
        
        return True
        
    except Exception as e:
        print(f"❌ 验证失败: {str(e)}")
        return False
    finally:
        db_manager.close_connection()

if __name__ == "__main__":
    print("=" * 50)
    print("AI绘画工具 - 提示词数据库初始化")
    print("=" * 50)
    
    # 初始化提示词到数据库
    success = init_prompts_to_database()
    
    if success:
        # 验证结果
        verify_prompts_in_database()
        print("\n✅ 提示词数据库初始化完成！")
    else:
        print("\n❌ 提示词数据库初始化失败！")
        sys.exit(1)
