#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
上传打包产物到对象存储并更新数据库发布记录

使用方法：
python upload_release.py --project_name AI绘画 --build_dir C:\\AIDraw\\dist --version 1.0.1 --changelog "修复BUG" [--mandatory]
"""

import argparse
import os
import sys
import zipfile
import shutil
import tempfile

# 添加项目根目录到sys.path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.core.storage import StorageManager
from src.utils.db_utils import DatabaseManager
from src.utils.config_utils import ConfigManager


def main():
    parser = argparse.ArgumentParser(description="上传打包产物到对象存储并更新app_updates")
    parser.add_argument("--project_name", required=True, help="项目名称，例如 AI绘画")
    parser.add_argument("--build_dir", required=True, help="打包输出目录路径，例如 C:\\AIDraw\\dist")
    parser.add_argument("--version", required=True, help="版本号，例如 1.0.1")
    parser.add_argument("--changelog", required=True, help="更新说明")
    parser.add_argument("--mandatory", action="store_true", help="是否强制更新")
    args = parser.parse_args()

    build_dir = args.build_dir
    if not os.path.exists(build_dir):
        print(f"❌ 打包目录不存在: {build_dir}")
        return 1

    # 获取项目根目录路径
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    config_path = os.path.join(project_root, 'config.yaml')
    
    # 初始化存储与数据库
    config_manager = ConfigManager(config_path)
    storage = StorageManager(config_manager)
    
    # 检查TOS配置
    tos_config = config_manager.get_config('storage.tos')
    if not tos_config or not all([tos_config.get('access_key'), tos_config.get('secret_key'), 
                                 tos_config.get('endpoint'), tos_config.get('region'), 
                                 tos_config.get('bucket_name')]):
        print("❌ TOS配置不完整")
        return 1
    
    # 检查数据库连接
    db = DatabaseManager.get_instance(config_path)
    if not db.get_connection():
        print("❌ 数据库连接失败")
        return 1

    # 创建临时目录
    project_version_dir = f"{args.project_name}_{args.version}"
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_project_dir = os.path.join(temp_dir, project_version_dir)
        os.makedirs(temp_project_dir, exist_ok=True)

        # 复制打包目录内容到临时项目目录
        print("📁 复制文件到临时目录...")
        for item in os.listdir(build_dir):
            src = os.path.join(build_dir, item)
            dst = os.path.join(temp_project_dir, item)
            if os.path.isdir(src):
                shutil.copytree(src, dst)
            else:
                shutil.copy2(src, dst)

        # 压缩为zip
        print("📦 压缩为zip...")
        zip_path = os.path.join(temp_dir, f"{project_version_dir}.zip")
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(temp_project_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, temp_project_dir)
                    zipf.write(file_path, arcname)

        # 上传zip到对象存储
        print("🔼 正在上传zip...")
        object_key = f"releases/{project_version_dir}.zip"
        url = storage.upload_image(zip_path, object_key=object_key)
        if not url:
            print("❌ 上传失败")
            return 1
        print(f"✅ 上传成功: {url}")

        # 写入/更新数据库记录
        print("🗄️ 更新数据库发布记录...")
        ok = db.save_app_update(args.version, args.changelog, url, args.mandatory)
        if not ok:
            print("❌ 更新数据库失败")
            return 1

    print("🎉 发布信息已更新！")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())





