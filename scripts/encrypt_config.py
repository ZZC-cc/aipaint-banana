#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
配置文件加密工具
将明文配置文件转换为加密格式
"""

import os
import sys
import yaml

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.utils.encrypted_config import convert_to_encrypted_config

def main():
    print("=" * 50)
    print("配置文件加密工具")
    print("=" * 50)
    
    # 检查配置文件是否存在
    config_files = []
    
    # 检查常见的配置文件路径
    possible_paths = [
        'config.yaml',
        'config_dev.yaml',
        'config.yaml.example'
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            config_files.append(path)
    
    if not config_files:
        print("❌ 未找到任何配置文件")
        print("请确保配置文件存在于以下位置之一:")
        for path in possible_paths:
            print(f"  - {path}")
        return 1
    
    print("找到以下配置文件:")
    for i, path in enumerate(config_files, 1):
        print(f"  {i}. {path}")
    
    # 选择要加密的文件
    if len(config_files) == 1:
        selected_path = config_files[0]
    else:
        try:
            choice = input(f"\n请选择要加密的文件 (1-{len(config_files)}): ").strip()
            index = int(choice) - 1
            if 0 <= index < len(config_files):
                selected_path = config_files[index]
            else:
                print("❌ 无效的选择")
                return 1
        except ValueError:
            print("❌ 请输入有效的数字")
            return 1
    
    # 生成加密配置文件路径
    if selected_path.endswith('.yaml'):
        encrypted_path = selected_path.replace('.yaml', '.enc')
    elif selected_path.endswith('.example'):
        encrypted_path = selected_path.replace('.example', '.enc')
    else:
        encrypted_path = selected_path + '.enc'
    
    print(f"\n[信息] 源文件: {selected_path}")
    print(f"[信息] 目标文件: {encrypted_path}")
    
    # 确认操作
    confirm = input("\n确认进行加密转换？(y/N): ").strip().lower()
    if confirm not in ['y', 'yes']:
        print("操作已取消")
        return 0
    
    # 执行转换
    print("\n[步骤] 开始加密转换...")
    
    try:
        success = convert_to_encrypted_config(selected_path, encrypted_path)
        
        if success:
            print("✅ 配置文件加密完成！")
            print(f"\n加密文件: {encrypted_path}")
            print("密钥文件: config.key")
            print("\n重要提醒:")
            print("1. 请妥善保管 config.key 文件，它是解密配置的唯一密钥")
            print("2. 建议删除或备份原明文配置文件")
            print("3. 打包时请确保 config.key 文件与可执行文件在同一目录")
            
            # 询问是否删除原文件
            delete_original = input("\n是否删除原明文配置文件？(y/N): ").strip().lower()
            if delete_original in ['y', 'yes']:
                try:
                    os.remove(selected_path)
                    print(f"✅ 已删除原文件: {selected_path}")
                except Exception as e:
                    print(f"⚠️  删除原文件失败: {e}")
            
            return 0
        else:
            print("❌ 配置文件加密失败")
            return 1
            
    except Exception as e:
        print(f"❌ 加密过程中出现错误: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())