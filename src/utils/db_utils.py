import logging
import pymysql
from pymysql.cursors import DictCursor
from ..utils.config_utils import ConfigManager
import time

logger = logging.getLogger(__name__)

class DatabaseManager:
    """数据库管理器，用于连接和操作MySQL数据库"""
    
    _instance = None
    
    @classmethod
    def get_instance(cls):
        """获取单例实例"""
        if cls._instance is None:
            cls._instance = DatabaseManager()
        return cls._instance
    
    def __init__(self):
        """初始化数据库管理器"""
        self.config_manager = ConfigManager()
        self.config = self.config_manager.get_config('database.mysql')
        self.connection = None
        
        # 只有在有数据库配置的情况下才初始化数据库
        if self.config:
            # 先尝试创建数据库（如果不存在）
            self.create_database_if_not_exists()
            # 然后初始化数据库表结构
            self.initialize_database()
        else:
            logger.warning("未找到数据库配置，数据库功能将不可用")
    
    def create_database_if_not_exists(self):
        """创建数据库（如果不存在）"""
        try:
            # 连接到MySQL服务器（不指定数据库）
            conn = pymysql.connect(
                host=self.config.get('host'),
                port=int(self.config.get('port', 3306)),
                user=self.config.get('username'),
                password=self.config.get('password'),
                charset='utf8mb4',
                cursorclass=DictCursor,
                autocommit=True
            )
            
            database_name = self.config.get('database')
            
            with conn.cursor() as cursor:
                # 检查数据库是否存在
                cursor.execute(f"SELECT SCHEMA_NAME FROM INFORMATION_SCHEMA.SCHEMATA WHERE SCHEMA_NAME = '{database_name}'")
                result = cursor.fetchone()
                
                if not result:
                    # 数据库不存在，创建数据库
                    cursor.execute(f"CREATE DATABASE {database_name} DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
                    logger.info(f"成功创建数据库: {database_name}")
                else:
                    logger.info(f"数据库已存在: {database_name}")
            
            conn.close()
            return True
        except Exception as e:
            logger.error(f"创建数据库失败: {str(e)}")
            return False
    
    def get_connection(self):
        """获取数据库连接
        
        Returns:
            pymysql.Connection: 数据库连接
        """
        # 检查是否有数据库配置
        if not self.config:
            logger.error("未找到数据库配置，无法连接数据库")
            return None
            
        try:
            if self.connection is None or not self.connection.open:
                self.connection = pymysql.connect(
                    host=self.config.get('host'),
                    port=int(self.config.get('port', 3306)),
                    user=self.config.get('username'),
                    password=self.config.get('password'),
                    database=self.config.get('database'),
                    charset='utf8mb4',
                    cursorclass=DictCursor,
                    autocommit=True
                )
            return self.connection
        except Exception as e:
            logger.error(f"数据库连接失败: {str(e)}")
            return None
    
    def close_connection(self):
        """关闭数据库连接"""
        if self.connection and self.connection.open:
            self.connection.close()
            self.connection = None
    
    def execute_query(self, sql, params=None):
        """执行查询语句
        
        Args:
            sql: SQL查询语句
            params: 查询参数
            
        Returns:
            list: 查询结果，如果数据库不可用则返回空列表
        """
        try:
            connection = self.get_connection()
            if not connection:
                logger.warning("数据库连接不可用，无法执行查询")
                return []
                
            with connection.cursor() as cursor:
                cursor.execute(sql, params or ())
                result = cursor.fetchall()
                return result
        except Exception as e:
            logger.error(f"执行查询失败: {str(e)}")
            logger.error(f"SQL: {sql}")
            logger.error(f"参数: {params}")
            return []
    
    def execute_update(self, sql, params=None):
        """执行更新语句
        
        Args:
            sql: SQL更新语句
            params: 更新参数
            
        Returns:
            int: 受影响的行数，如果数据库不可用则返回0
        """
        try:
            connection = self.get_connection()
            if not connection:
                logger.warning("数据库连接不可用，无法执行更新")
                return 0
                
            with connection.cursor() as cursor:
                affected_rows = cursor.execute(sql, params or ())
                return affected_rows
        except Exception as e:
            logger.error(f"执行更新失败: {str(e)}")
            logger.error(f"SQL: {sql}")
            logger.error(f"参数: {params}")
            return 0
    
    def execute_insert(self, sql, params=None):
        """执行插入语句
        
        Args:
            sql: SQL插入语句
            params: 插入参数
            
        Returns:
            int: 插入的ID，如果数据库不可用则返回0
        """
        try:
            connection = self.get_connection()
            if not connection:
                logger.warning("数据库连接不可用，无法执行插入")
                return 0
                
            with connection.cursor() as cursor:
                cursor.execute(sql, params or ())
                return cursor.lastrowid
        except Exception as e:
            logger.error(f"执行插入失败: {str(e)}")
            logger.error(f"SQL: {sql}")
            logger.error(f"参数: {params}")
            return 0
    
    def initialize_database(self):
        """初始化数据库，创建必要的表（如果不存在）"""
        try:
            connection = self.get_connection()
            if not connection:
                logger.error("无法初始化数据库：连接失败")
                return
            
            # 检查users表是否需要更新（添加credits字段）
            self.update_users_table_schema()
            
            # 创建用户表（如果不存在）
            users_created = self.create_users_table()
            
            # 只有当用户表创建成功后才创建其他表
            if users_created:
                # 创建用户配置表（如果不存在）
                self.create_user_configs_table()
                
                # 创建生成记录表（如果不存在）
                self.create_generation_records_table()
                
                logger.info("数据库表结构检查完成")
            else:
                logger.error("用户表创建失败，跳过其他表的创建")
        except Exception as e:
            logger.error(f"数据库初始化失败: {str(e)}")
            
    def update_users_table_schema(self):
        """检查并更新users表结构，添加缺失的列"""
        try:
            # 检查credits列是否存在
            check_sql = """
            SELECT COUNT(*) as count 
            FROM information_schema.COLUMNS 
            WHERE TABLE_SCHEMA = %s 
            AND TABLE_NAME = 'users' 
            AND COLUMN_NAME = 'credits'
            """
            
            # 获取当前数据库名
            db_name = self.config.get('database', '')
            
            result = self.execute_query(check_sql, (db_name,))
            if result and result[0]['count'] == 0:
                # credits列不存在，添加它
                logger.info("正在添加缺失的credits列到users表...")
                alter_sql = """
                ALTER TABLE users 
                ADD COLUMN credits INT DEFAULT 20 COMMENT '用户剩余免费使用次数' 
                AFTER email
                """
                self.execute_update(alter_sql)
                logger.info("成功添加credits列到users表")
                return True
            return False
        except Exception as e:
            logger.error(f"检查或更新users表结构失败: {str(e)}")
            return False
    
    def create_users_table(self):
        """创建用户表
        
        Returns:
            bool: 表是否创建成功
        """
        try:
            sql = """
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) NOT NULL UNIQUE,
                password VARCHAR(100) NOT NULL,
                nickname VARCHAR(50),
                avatar_url VARCHAR(255),
                email VARCHAR(100),
                credits INT DEFAULT 20 COMMENT '用户剩余免费使用次数',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP NULL DEFAULT NULL,
                status TINYINT DEFAULT 1 COMMENT '1: 正常, 0: 禁用',
                INDEX idx_username (username)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
            result = self.execute_update(sql)
            
            if result is not None:
                # 添加默认管理员账户
                self.add_default_admin()
                return True
            return False
        except Exception as e:
            logger.error(f"创建用户表失败: {str(e)}")
            return False
    
    def create_user_configs_table(self):
        """创建用户配置表
        
        Returns:
            bool: 表是否创建成功
        """
        try:
            # 先尝试删除旧表（如果存在）
            try:
                self.execute_update("DROP TABLE IF EXISTS user_configs")
                logger.info("已删除旧的用户配置表")
            except Exception as e:
                logger.warning(f"删除旧的用户配置表失败: {str(e)}")
                
            # 创建新的用户配置表，每个用户只有一条记录，使用JSON存储所有配置
            sql = """
            CREATE TABLE IF NOT EXISTS user_configs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL UNIQUE,
                config_json JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
            result = self.execute_update(sql)
            logger.info("已创建新的用户配置表")
            return result is not None
        except Exception as e:
            logger.error(f"创建用户配置表失败: {str(e)}")
            return False
    
    def create_generation_records_table(self):
        """创建生成记录表
        
        Returns:
            bool: 表是否创建成功
        """
        try:
            sql = """
            CREATE TABLE IF NOT EXISTS generation_records (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                prompt TEXT NOT NULL,
                image_url VARCHAR(255) NOT NULL,
                parameters JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                INDEX idx_user_id (user_id),
                INDEX idx_created_at (created_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
            result = self.execute_update(sql)
            
            # 创建图片上传记录表
            self.create_image_upload_records_table()
            
            return result is not None
        except Exception as e:
            logger.error(f"创建生成记录表失败: {str(e)}")
            return False
    
    def create_image_upload_records_table(self):
        """创建图片上传记录表
        
        Returns:
            bool: 表是否创建成功
        """
        try:
            sql = """
            CREATE TABLE IF NOT EXISTS image_upload_records (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                file_path VARCHAR(500) NOT NULL,
                file_hash VARCHAR(32) NOT NULL,
                image_url VARCHAR(500) NOT NULL,
                object_key VARCHAR(255) NOT NULL,
                file_size BIGINT NOT NULL,
                upload_count INT DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                UNIQUE KEY idx_file_hash_user (file_hash, user_id),
                INDEX idx_user_id (user_id),
                INDEX idx_file_hash (file_hash),
                INDEX idx_created_at (created_at),
                INDEX idx_updated_at (updated_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
            result = self.execute_update(sql)
            logger.info("已创建图片上传记录表")
            return result is not None
        except Exception as e:
            logger.error(f"创建图片上传记录表失败: {str(e)}")
            return False
    
    def add_default_admin(self):
        """添加默认管理员账户"""
        try:
            # 检查是否已存在管理员账户
            sql = "SELECT id FROM users WHERE username = 'admin'"
            result = self.execute_query(sql)
            
            if not result:
                # 添加默认管理员账户，密码为 admin123（使用明文密码）
                sql = """
                INSERT INTO users (username, password, nickname, status)
                VALUES ('admin', 'admin123', '管理员', 1)
                """
                self.execute_insert(sql)
                logger.info("已创建默认管理员账户: admin/admin123")
        except Exception as e:
            logger.error(f"添加默认管理员账户失败: {str(e)}")
    
    def get_image_upload_record(self, user_id, file_hash):
        """获取图片上传记录
        
        Args:
            user_id: 用户ID
            file_hash: 文件哈希值
            
        Returns:
            dict: 上传记录信息，如果不存在则返回None
        """
        try:
            sql = """
            SELECT * FROM image_upload_records 
            WHERE user_id = %s AND file_hash = %s 
            AND updated_at >= DATE_SUB(NOW(), INTERVAL 1 HOUR)
            """
            result = self.execute_query(sql, (user_id, file_hash))
            return result[0] if result else None
        except Exception as e:
            logger.error(f"获取图片上传记录失败: {str(e)}")
            return None
    
    def add_image_upload_record(self, user_id, file_path, file_hash, image_url, object_key, file_size):
        """添加图片上传记录
        
        Args:
            user_id: 用户ID
            file_path: 文件路径
            file_hash: 文件哈希值
            image_url: 图片URL
            object_key: 对象键名
            file_size: 文件大小
            
        Returns:
            int: 插入的记录ID
        """
        try:
            # 先检查是否已存在记录
            existing_record = self.get_image_upload_record(user_id, file_hash)
            
            if existing_record:
                # 更新现有记录
                sql = """
                UPDATE image_upload_records 
                SET upload_count = upload_count + 1, 
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
                """
                self.execute_update(sql, (existing_record['id'],))
                return existing_record['id']
            else:
                # 插入新记录
                sql = """
                INSERT INTO image_upload_records 
                (user_id, file_path, file_hash, image_url, object_key, file_size)
                VALUES (%s, %s, %s, %s, %s, %s)
                """
                return self.execute_insert(sql, (user_id, file_path, file_hash, image_url, object_key, file_size))
        except Exception as e:
            logger.error(f"添加图片上传记录失败: {str(e)}")
            return 0
