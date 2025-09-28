#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.utils.db_utils import DatabaseManager

def check_users_in_database():
    """检查数据库中的用户数据"""
    print("=== 检查数据库中的用户数据 ===")
    
    db_manager = DatabaseManager.get_instance()
    
    # 检查users表
    sql = "SELECT * FROM users"
    users = db_manager.execute_query(sql)
    
    print(f"用户数量: {len(users)}")
    
    for user in users:
        print(f"用户: {user}")
    
    # 检查默认管理员账户
    sql = "SELECT * FROM users WHERE username = 'admin'"
    admin_user = db_manager.execute_query(sql)
    
    print(f"\n管理员账户: {admin_user}")
    
    if admin_user:
        print(f"管理员密码字段: {admin_user[0].get('password', 'N/A')}")

if __name__ == "__main__":
    check_users_in_database()