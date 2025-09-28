#!/usr/bin/env python3
"""
向数据库添加程序更新记录
使用说明：python add_update_to_db.py <版本号> <更新说明> <下载地址> [是否强制更新]
"""

import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.utils.db_utils import DatabaseManager

def add_update_record(version, changelog, download_url, is_mandatory=False):
    """
    向数据库添加更新记录
    
    Args:
        version: 版本号 (如: 1.0.1)
        changelog: 更新说明
        download_url: 下载地址
        is_mandatory: 是否强制更新 (默认False)
    
    Returns:
        bool: 是否成功添加
    """
    try:
        db = DatabaseManager.get_instance()
        
        # 检查数据库连接
        if not db.get_connection():
            print("✗ 数据库连接失败，请检查数据库配置")
            return False
        
        # 添加更新记录
        success = db.save_app_update(version, changelog, download_url, is_mandatory)
        
        if success:
            print(f"✓ 成功添加版本 {version} 的更新记录")
            print(f"   更新说明: {changelog}")
            print(f"   下载地址: {download_url}")
            print(f"   强制更新: {'是' if is_mandatory else '否'}")
        else:
            print("✗ 添加更新记录失败")
            
        return success
        
    except Exception as e:
        print(f"✗ 添加更新记录时出现异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def list_updates():
    """列出所有更新记录"""
    try:
        db = DatabaseManager.get_instance()
        
        if not db.get_connection():
            print("✗ 数据库连接失败")
            return
        
        # 查询所有更新记录
        sql = """
        SELECT version, changelog, download_url, is_mandatory, created_at, updated_at
        FROM app_updates
        ORDER BY created_at DESC
        """
        
        updates = db.execute_query(sql)
        
        if not updates:
            print("数据库中没有更新记录")
            return
        
        print("=== 当前更新记录 ===")
        for i, update in enumerate(updates, 1):
            print(f"{i}. 版本: {update['version']}")
            print(f"   更新说明: {update['changelog']}")
            print(f"   下载地址: {update['download_url']}")
            print(f"   强制更新: {'是' if update['is_mandatory'] else '否'}")
            print(f"   创建时间: {update['created_at']}")
            print(f"   更新时间: {update.get('updated_at', 'N/A')}")
            print("   ---")
            
    except Exception as e:
        print(f"获取更新记录失败: {e}")

def main():
    """主函数"""
    if len(sys.argv) < 4:
        print("使用说明:")
        print("  python add_update_to_db.py <版本号> <更新说明> <下载地址> [是否强制更新]")
        print("")
        print("示例:")
        print("  python add_update_to_db.py 1.0.1 \"修复了若干bug，优化了用户体验\" https://example.com/update/AIDraw_v1.0.1.exe")
        print("  python add_update_to_db.py 1.0.2 \"安全更新，建议立即升级\" https://example.com/update/AIDraw_v1.0.2.exe true")
        print("")
        print("可选操作:")
        print("  python add_update_to_db.py list  # 列出所有更新记录")
        return
    
    if sys.argv[1] == "list":
        list_updates()
        return
    
    version = sys.argv[1]
    changelog = sys.argv[2]
    download_url = sys.argv[3]
    
    # 处理强制更新参数
    is_mandatory = False
    if len(sys.argv) > 4:
        mandatory_arg = sys.argv[4].lower()
        is_mandatory = mandatory_arg in ['true', '1', 'yes', 'y']
    
    print(f"正在添加版本 {version} 的更新记录...")
    
    success = add_update_record(version, changelog, download_url, is_mandatory)
    
    if success:
        print("\n✅ 更新记录添加成功！")
        print("用户现在可以在程序中看到这个更新并选择安装。")
    else:
        print("\n❌ 更新记录添加失败")
        print("请检查数据库连接和配置。")

if __name__ == "__main__":
    main()