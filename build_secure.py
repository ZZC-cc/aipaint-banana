#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
安全打包脚本 - 支持配置文件加密
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def main():
    print("=" * 50)
    print("AI绘画应用 - 安全打包工具")
    print("=" * 50)
    
    # 检查PyInstaller是否安装
    try:
        import PyInstaller
    except ImportError:
        print("❌ PyInstaller未安装，请先安装: pip install pyinstaller")
        return 1
    
    # 检查配置文件
    config_files = []
    
    # 检查常见的配置文件
    possible_paths = [
        'config.yaml',
        'config.enc',
        'config_dev.yaml'
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            config_files.append(path)
    
    if not config_files:
        print("❌ 未找到任何配置文件")
        print("请先创建配置文件或运行加密转换工具")
        return 1
    
    print("找到以下配置文件:")
    for i, path in enumerate(config_files, 1):
        print(f"  {i}. {path}")
    
    # 选择配置文件
    selected_config = None
    if len(config_files) == 1:
        selected_config = config_files[0]
    else:
        try:
            choice = input(f"\n请选择要打包的配置文件 (1-{len(config_files)}): ").strip()
            index = int(choice) - 1
            if 0 <= index < len(config_files):
                selected_config = config_files[index]
            else:
                print("❌ 无效的选择")
                return 1
        except ValueError:
            print("❌ 请输入有效的数字")
            return 1
    
    # 检查是否需要加密
    if selected_config.endswith('.yaml') and not selected_config.endswith('.enc'):
        print(f"\n⚠️  检测到明文配置文件: {selected_config}")
        encrypt_choice = input("是否先进行加密转换？(Y/n): ").strip().lower()
        
        if encrypt_choice in ['', 'y', 'yes']:
            # 运行加密转换
            print("\n[步骤] 执行配置文件加密...")
            result = subprocess.run([
                sys.executable, 'scripts/encrypt_config.py'
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ 配置文件加密完成")
                selected_config = selected_config.replace('.yaml', '.enc')
            else:
                print("❌ 配置文件加密失败")
                print(result.stdout)
                print(result.stderr)
                return 1
    
    # 确定打包配置
    build_dir = "dist_secure"
    
    # 清理之前的构建
    if os.path.exists(build_dir):
        print(f"\n[步骤] 清理构建目录: {build_dir}")
        shutil.rmtree(build_dir)
    
    if os.path.exists("build"):
        shutil.rmtree("build")
    
    # 构建datas列表，只包含实际存在的文件
    datas_items = []
    
    # 添加必须的文件
    datas_items.append(("requirements.txt", "."))
    datas_items.append((selected_config, "."))
    datas_items.append(("resources/", "resources/"))
    
    # 添加存在的文件
    if os.path.exists("config.key"):
        datas_items.append(("config.key", "."))
    
    if os.path.exists("assets"):
        datas_items.append(("assets/", "assets/"))
    
    # 将datas列表转换为字符串格式
    datas_str = "\n        ".join([f"('{src}', '{dst}')" for src, dst in datas_items])
    
    # 创建PyInstaller spec文件内容
    spec_content = f"""
# -*- mode: python ; coding: utf-8 -*-

import sys
from pathlib import Path

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        {datas_str}
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# 添加加密配置相关的隐藏导入
for mod in ['cryptography', 'cryptography.fernet', 'cryptography.hazmat', 'cryptography.hazmat.primitives']:
    a.hiddenimports.append(mod)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='AIPaint_Banana',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='resources/icon.ico' if Path('resources/icon.ico').exists() else None,
)
"""
    
    # 写入spec文件
    spec_file = "build_secure.spec"
    with open(spec_file, 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print(f"\n[步骤] 开始打包应用...")
    print(f"配置文件: {selected_config}")
    print(f"输出目录: {build_dir}")
    
    # 执行打包命令
    cmd = [
        'pyinstaller',
        '--distpath', build_dir,
        '--workpath', 'build',
        '--specpath', '.',
        spec_file
    ]
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ 打包完成!")
        
        # 显示打包结果
        exe_path = os.path.join(build_dir, 'AIPaint_Banana.exe')
        if os.path.exists(exe_path):
            file_size = os.path.getsize(exe_path)
            print(f"\n📦 生成的可执行文件: {exe_path}")
            print(f"📊 文件大小: {file_size / 1024 / 1024:.2f} MB")
            
            # 检查配置文件是否包含在打包结果中
            dist_config_path = os.path.join(build_dir, selected_config)
            if os.path.exists(dist_config_path):
                print(f"🔒 加密配置文件已包含: {selected_config}")
            
            # 检查密钥文件
            dist_key_path = os.path.join(build_dir, 'config.key')
            if os.path.exists(dist_key_path):
                print(f"🔑 加密密钥已包含: config.key")
            else:
                print("⚠️  警告: 未找到加密密钥文件，请确保 config.key 存在于项目根目录")
            
            # 删除打包目录中的明文配置文件（如果存在）
            yaml_files_to_delete = ['config.yaml', 'config_dev.yaml']
            for yaml_file in yaml_files_to_delete:
                yaml_path = os.path.join(build_dir, yaml_file)
                if os.path.exists(yaml_path):
                    os.remove(yaml_path)
                    print(f"🗑️  已删除明文配置文件: {yaml_file}")
        
        # 清理临时文件
        if os.path.exists(spec_file):
            os.remove(spec_file)
        
        print("\n🎉 安全打包完成！")
        print("\n重要提醒:")
        print("1. 请确保 config.key 文件与可执行文件在同一目录")
        print("2. 配置文件已加密，无法直接查看敏感信息")
        print("3. 如需修改配置，请使用应用内的配置界面")
        print("4. 明文配置文件已从打包目录中删除")
        
        return 0
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 打包失败: {e}")
        print("标准输出:", e.stdout)
        print("错误输出:", e.stderr)
        return 1
    except Exception as e:
        print(f"❌ 打包过程中出现错误: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())