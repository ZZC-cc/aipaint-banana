#!/usr/bin/env python3
"""
清理图片上传记录脚本
用于清理过期的上传记录
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.utils.db_utils import DatabaseManager

def clean_old_records():
    """清理1小时前的上传记录"""
    db_manager = DatabaseManager.get_instance()
    
    if not db_manager.config:
        print("❌ 数据库配置不存在")
        return False
    
    try:
        # 查询1小时前的记录数量
        count_sql = """
        SELECT COUNT(*) as count 
        FROM image_upload_records 
        WHERE updated_at < DATE_SUB(NOW(), INTERVAL 1 HOUR)
        """
        result = db_manager.execute_query(count_sql)
        old_count = result[0]['count'] if result else 0
        
        if old_count == 0:
            print("✅ 没有需要清理的过期记录")
            return True
        
        print(f"📊 发现 {old_count} 条过期记录")
        
        # 删除过期记录
        delete_sql = """
        DELETE FROM image_upload_records 
        WHERE updated_at < DATE_SUB(NOW(), INTERVAL 1 HOUR)
        """
        affected_rows = db_manager.execute_update(delete_sql)
        
        print(f"✅ 成功清理 {affected_rows} 条过期记录")
        return True
        
    except Exception as e:
        print(f"❌ 清理记录时出错: {str(e)}")
        return False

def show_stats():
    """显示上传统计信息"""
    db_manager = DatabaseManager.get_instance()
    
    if not db_manager.config:
        print("❌ 数据库配置不存在")
        return
    
    try:
        # 查询统计信息
        stats_sql = """
        SELECT 
            COUNT(*) as total_records,
            COUNT(DISTINCT user_id) as total_users,
            COUNT(DISTINCT file_hash) as unique_files,
            SUM(upload_count) as total_uploads,
            SUM(file_size) as total_size,
            MIN(created_at) as oldest_record,
            MAX(updated_at) as newest_record
        FROM image_upload_records
        """
        result = db_manager.execute_query(stats_sql)
        
        if result:
            stats = result[0]
            print("📊 上传统计信息:")
            print(f"   总记录数: {stats['total_records']}")
            print(f"   用户数量: {stats['total_users']}")
            print(f"   唯一文件: {stats['unique_files']}")
            print(f"   总上传次数: {stats['total_uploads'] or 0}")
            print(f"   总文件大小: {stats['total_size'] or 0} 字节")
            print(f"   最早记录: {stats['oldest_record']}")
            print(f"   最新记录: {stats['newest_record']}")
        
        # 查询过期记录
        old_sql = """
        SELECT COUNT(*) as count 
        FROM image_upload_records 
        WHERE updated_at < DATE_SUB(NOW(), INTERVAL 1 HOUR)
        """
        old_result = db_manager.execute_query(old_sql)
        old_count = old_result[0]['count'] if old_result else 0
        
        print(f"   过期记录: {old_count} 条")
        
    except Exception as e:
        print(f"❌ 获取统计信息时出错: {str(e)}")

def clean_all_records():
    """清理所有上传记录"""
    db_manager = DatabaseManager.get_instance()
    
    if not db_manager.config:
        print("❌ 数据库配置不存在")
        return False
    
    try:
        # 查询总记录数
        count_sql = "SELECT COUNT(*) as count FROM image_upload_records"
        result = db_manager.execute_query(count_sql)
        total_count = result[0]['count'] if result else 0
        
        if total_count == 0:
            print("✅ 没有需要清理的记录")
            return True
        
        print(f"⚠️  将删除所有 {total_count} 条上传记录")
        confirm = input("确定要删除所有记录吗？(y/N): ").strip().lower()
        
        if confirm not in ['y', 'yes']:
            print("操作已取消")
            return False
        
        # 删除所有记录
        delete_sql = "DELETE FROM image_upload_records"
        affected_rows = db_manager.execute_update(delete_sql)
        
        print(f"✅ 成功删除 {affected_rows} 条记录")
        return True
        
    except Exception as e:
        print(f"❌ 删除记录时出错: {str(e)}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("图片上传记录管理工具")
    print("=" * 50)
    
    while True:
        print("\n请选择操作:")
        print("1. 显示统计信息")
        print("2. 清理过期记录（1小时前）")
        print("3. 清理所有记录")
        print("4. 退出")
        
        choice = input("\n请输入选择 (1-4): ").strip()
        
        if choice == '1':
            show_stats()
        elif choice == '2':
            print("\n正在清理过期记录...")
            clean_old_records()
        elif choice == '3':
            print("\n正在清理所有记录...")
            clean_all_records()
        elif choice == '4':
            print("退出程序")
            break
        else:
            print("❌ 无效选择，请重新输入")
    
    print("\n感谢使用！")
