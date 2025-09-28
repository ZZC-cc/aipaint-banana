import hashlib
import logging
import time
import json
from ..utils.db_utils import DatabaseManager
from ..utils.config_utils import ConfigManager

logger = logging.getLogger(__name__)

class UserManager:
    """用户管理器，用于用户登录、注册和配置管理"""
    
    _instance = None
    
    @classmethod
    def get_instance(cls, config_path=None):
        """获取单例实例
        
        Args:
            config_path: 配置文件路径，如果为None则使用默认配置
        """
        if cls._instance is None:
            cls._instance = UserManager(config_path=config_path)
        return cls._instance

    def __init__(self, config_path=None):
        """初始化用户管理器
        
        Args:
            config_path: 配置文件路径，如果为None则使用默认配置
        """
        self.db_manager = DatabaseManager.get_instance(config_path=config_path)
        self.config_manager = ConfigManager(config_path=config_path)
        self.current_user = None
    
    def login(self, username, password):
        """用户登录
        
        Args:
            username: 用户名
            password: 密码
            
        Returns:
            dict: 用户信息，登录失败则返回None
        """
        # 检查数据库配置是否存在
        if not self.db_manager.config:
            # 如果没有数据库配置，使用默认管理员账户
            if username == "admin" and password == "admin123":
                # 创建一个默认用户
                user = {
                    'id': 1,
                    'username': 'admin',
                    'nickname': '管理员',
                    'avatar_url': None,
                    'email': None,
                    'credits': 20,  # 默认20次免费使用次数
                    'status': 1,
                    'created_at': None
                }
                
                # 设置当前用户
                self.current_user = user
                
                # 尝试加载默认配置
                logger.info("使用默认管理员账户登录，加载默认配置")
                
                # 设置当前用户后，加载用户配置
                self.load_user_configs()
                
                return user
            return None
            
        try:
            # 使用明文密码直接查询（不再使用MD5加密）
            logger.info(f"尝试登录用户: {username}，使用明文密码")
            
            # 查询用户
            sql = """
            SELECT id, username, nickname, avatar_url, email, credits, status, created_at
            FROM users
            WHERE username = %s AND password = %s AND status = 1
            """
            result = self.db_manager.execute_query(sql, (username, password))
            
            if result:
                user = result[0]
                logger.info(f"用户 {username} 登录成功，ID: {user['id']}")
                
                # 更新最后登录时间
                update_sql = """
                UPDATE users SET last_login = NOW()
                WHERE id = %s
                """
                self.db_manager.execute_update(update_sql, (user['id'],))
                
                # 设置当前用户
                self.current_user = user
                
                # 加载用户配置
                logger.info(f"加载用户 {username} 的配置")
                self.load_user_configs()
                
                return user
            
            logger.warning(f"用户 {username} 登录失败：用户名或密码错误")
            return None
        except Exception as e:
            logger.error(f"用户登录失败: {str(e)}")
            return None
    
    def logout(self):
        """用户登出"""
        self.current_user = None
    
    def get_current_user(self):
        """获取当前用户
        
        Returns:
            dict: 当前用户信息，未登录则返回None
        """
        return self.current_user
    
    def is_logged_in(self):
        """检查是否已登录
        
        Returns:
            bool: 是否已登录
        """
        return self.current_user is not None

    def is_admin(self):
        """检查当前用户是否为管理员
        
        Returns:
            bool: 是否为管理员
        """
        if not self.current_user:
            return False
        return self.current_user.get('username') == 'admin'
    
    def get_user_by_id(self, user_id):
        """根据ID获取用户
        
        Args:
            user_id: 用户ID
            
        Returns:
            dict: 用户信息，不存在则返回None
        """
        try:
            sql = """
            SELECT id, username, nickname, avatar_url, email, credits, status, created_at
            FROM users
            WHERE id = %s
            """
            result = self.db_manager.execute_query(sql, (user_id,))
            return result[0] if result else None
        except Exception as e:
            logger.error(f"获取用户失败: {str(e)}")
            return None
    
    def update_user_profile(self, user_id, nickname=None, email=None):
        """更新用户资料
        
        Args:
            user_id: 用户ID
            nickname: 昵称
            email: 邮箱
            
        Returns:
            bool: 是否更新成功
        """
        try:
            updates = []
            params = []
            
            if nickname is not None:
                updates.append("nickname = %s")
                params.append(nickname)
            
            if email is not None:
                updates.append("email = %s")
                params.append(email)
            
            if not updates:
                return False
            
            sql = f"UPDATE users SET {', '.join(updates)} WHERE id = %s"
            params.append(user_id)
            
            affected_rows = self.db_manager.execute_update(sql, tuple(params))
            
            # 如果是当前用户，更新当前用户信息
            if self.current_user and self.current_user['id'] == user_id:
                if nickname is not None:
                    self.current_user['nickname'] = nickname
                if email is not None:
                    self.current_user['email'] = email
            
            return affected_rows > 0
        except Exception as e:
            logger.error(f"更新用户资料失败: {str(e)}")
            return False
    
    def update_user_avatar(self, user_id, avatar_url):
        """更新用户头像
        
        Args:
            user_id: 用户ID
            avatar_url: 头像URL
            
        Returns:
            bool: 是否更新成功
        """
        try:
            logger.info(f"更新用户头像: user_id={user_id}, avatar_url={avatar_url}")
            
            sql = "UPDATE users SET avatar_url = %s WHERE id = %s"
            affected_rows = self.db_manager.execute_update(sql, (avatar_url, user_id))
            
            logger.info(f"更新用户头像结果: affected_rows={affected_rows}")
            
            # 如果是当前用户，更新当前用户信息
            if self.current_user and self.current_user['id'] == user_id:
                self.current_user['avatar_url'] = avatar_url
                logger.info("当前用户头像已更新")
                
            return affected_rows > 0
        except Exception as e:
            logger.error(f"更新用户头像失败: {str(e)}")
            return False
    
    def add_generation_record(self, user_id, prompt, image_url, parameters=None):
        """添加生成记录
        
        Args:
            user_id: 用户ID
            prompt: 提示词
            image_url: 图片URL
            parameters: 生成参数
            
        Returns:
            int: 记录ID，失败则返回None
        """
        # 如果没有数据库配置，直接返回
        if not self.db_manager.config:
            return None
            
        try:
            sql = """
            INSERT INTO generation_records (user_id, prompt, image_url, parameters)
            VALUES (%s, %s, %s, %s)
            """
            
            # 将参数转换为JSON字符串
            params_json = json.dumps(parameters) if parameters else None
            
            record_id = self.db_manager.execute_insert(sql, (user_id, prompt, image_url, params_json))
            return record_id
        except Exception as e:
            logger.error(f"添加生成记录失败: {str(e)}")
            return None
    
    def get_user_generation_records(self, user_id, limit=10, offset=0):
        """获取用户生成记录
        
        Args:
            user_id: 用户ID
            limit: 限制数量
            offset: 偏移量
            
        Returns:
            list: 生成记录列表
        """
        try:
            sql = """
            SELECT id, prompt, image_url, parameters, created_at
            FROM generation_records
            WHERE user_id = %s
            ORDER BY created_at DESC
            LIMIT %s OFFSET %s
            """
            records = self.db_manager.execute_query(sql, (user_id, limit, offset))
            
            # 解析参数JSON
            for record in records:
                if record['parameters']:
                    record['parameters'] = json.loads(record['parameters'])
                else:
                    record['parameters'] = {}
            
            return records
        except Exception as e:
            logger.error(f"获取用户生成记录失败: {str(e)}")
            return []
    
    def count_user_generation_records(self, user_id):
        """统计用户生成记录数量
        
        Args:
            user_id: 用户ID
            
        Returns:
            int: 记录数量
        """
        # 如果没有数据库配置，直接返回0
        if not self.db_manager.config:
            return 0
            
        try:
            sql = "SELECT COUNT(*) as count FROM generation_records WHERE user_id = %s"
            result = self.db_manager.execute_query(sql, (user_id,))
            return result[0]['count'] if result else 0
        except Exception as e:
            logger.error(f"统计用户生成记录数量失败: {str(e)}")
            return 0
    
    def set_user_config(self, user_id, key, value):
        """设置用户配置
        
        Args:
            user_id: 用户ID
            key: 配置键
            value: 配置值
            
        Returns:
            bool: 是否设置成功
        """
        try:
            # 获取当前用户的配置JSON
            config_json = self.get_user_config_json(user_id)
            
            # 更新配置值
            keys = key.split('.')
            current = config_json
            
            # 遍历键路径，创建必要的嵌套结构
            for i, k in enumerate(keys[:-1]):
                if k not in current or not isinstance(current[k], dict):
                    current[k] = {}
                current = current[k]
            
            # 设置最终键的值
            current[keys[-1]] = value
            
            # 保存更新后的配置
            return self.save_user_config_json(user_id, config_json)
        except Exception as e:
            logger.error(f"设置用户配置失败: {str(e)}")
            return False
            
    def get_user_config_json(self, user_id):
        """获取用户的完整配置JSON
        
        Args:
            user_id: 用户ID
            
        Returns:
            dict: 用户配置JSON
        """
        try:
            sql = "SELECT config_json FROM user_configs WHERE user_id = %s"
            result = self.db_manager.execute_query(sql, (user_id,))
            
            if result and result[0]['config_json']:
                return result[0]['config_json']
            else:
                return {}
        except Exception as e:
            logger.error(f"获取用户配置JSON失败: {str(e)}")
            return {}
            
    def save_user_config_json(self, user_id, config_json):
        """保存用户的完整配置JSON
        
        Args:
            user_id: 用户ID
            config_json: 配置JSON
            
        Returns:
            bool: 是否保存成功
        """
        try:
            # 检查用户配置是否存在
            check_sql = "SELECT id FROM user_configs WHERE user_id = %s"
            result = self.db_manager.execute_query(check_sql, (user_id,))
            
            if result:
                # 更新配置
                sql = """
                UPDATE user_configs
                SET config_json = %s, updated_at = NOW()
                WHERE user_id = %s
                """
                self.db_manager.execute_update(sql, (json.dumps(config_json), user_id))
            else:
                # 插入配置
                sql = """
                INSERT INTO user_configs (user_id, config_json)
                VALUES (%s, %s)
                """
                self.db_manager.execute_insert(sql, (user_id, json.dumps(config_json)))
            
            return True
        except Exception as e:
            logger.error(f"保存用户配置JSON失败: {str(e)}")
            return False
    
    def get_user_config(self, user_id, key, default=None):
        """获取用户配置
        
        Args:
            user_id: 用户ID
            key: 配置键
            default: 默认值
            
        Returns:
            str: 配置值
        """
        try:
            # 获取完整配置JSON
            config_json = self.get_user_config_json(user_id)
            if not config_json:
                return default
                
            # 解析键路径
            keys = key.split('.')
            current = config_json
            
            # 遍历键路径
            for k in keys:
                if k not in current:
                    return default
                current = current[k]
                
            return current
        except Exception as e:
            logger.error(f"获取用户配置失败: {str(e)}")
            return default
    
    def get_all_user_configs(self, user_id):
        """获取用户所有配置
        
        Args:
            user_id: 用户ID
            
        Returns:
            dict: 配置字典
        """
        try:
            # 直接返回完整的配置JSON
            return self.get_user_config_json(user_id)
        except Exception as e:
            logger.error(f"获取用户所有配置失败: {str(e)}")
            return {}
    
    def update_user_credits(self, user_id, delta):
        """更新用户剩余次数
        
        Args:
            user_id: 用户ID
            delta: 变化量，正数为增加，负数为减少
            
        Returns:
            bool: 是否更新成功
        """
        try:
            # 首先获取用户当前剩余次数
            sql_select = """
            SELECT credits FROM users WHERE id = %s
            """
            result = self.db_manager.execute_query(sql_select, (user_id,))
            
            if not result:
                logger.error(f"更新用户剩余次数失败: 用户 {user_id} 不存在")
                return False
            
            current_credits = result[0]['credits'] or 0
            new_credits = max(0, current_credits + delta)  # 确保不会小于0
            
            # 更新用户剩余次数
            sql_update = """
            UPDATE users SET credits = %s WHERE id = %s
            """
            self.db_manager.execute_update(sql_update, (new_credits, user_id))
            
            # 如果当前用户是正在操作的用户，更新当前用户对象
            if self.current_user and self.current_user['id'] == user_id:
                self.current_user['credits'] = new_credits
            
            logger.info(f"用户 {user_id} 剩余次数更新: {current_credits} -> {new_credits}")
            return True
        except Exception as e:
            logger.error(f"更新用户剩余次数失败: {str(e)}")
            return False
    
    def load_user_configs(self):
        """加载当前用户配置"""
        if not self.current_user:
            logger.warning("未登录用户，无法加载用户配置")
            return
            
        # 如果没有数据库配置，直接返回
        if not self.db_manager.config:
            logger.warning("数据库未配置，无法加载用户配置")
            return
        
        # 获取用户所有配置
        user_configs = self.get_all_user_configs(self.current_user['id'])
        
        if not user_configs:
            logger.info(f"用户 {self.current_user['username']} 没有自定义配置，使用全局配置")
            # 如果没有用户配置，将当前全局配置保存到用户配置中
            self.save_global_config_to_user()
        else:
            logger.info(f"加载用户 {self.current_user['username']} 的配置: {list(user_configs.keys())}")
            
        # 设置用户配置
        for key, value in user_configs.items():
            self.config_manager.set_user_config(key, value)
            
        # 确保配置已加载
        logger.info(f"用户 {self.current_user['username']} 配置加载完成")
        
    def save_global_config_to_user(self):
        """将全局配置保存到当前用户的配置中"""
        if not self.current_user:
            logger.warning("未登录用户，无法保存配置")
            return
            
        # 如果没有数据库配置，直接返回
        if not self.db_manager.config:
            logger.warning("数据库未配置，无法保存用户配置")
            return
            
        logger.info(f"为用户 {self.current_user['username']} 创建初始配置")
        
        # 获取全局配置的主要部分
        global_config = self.config_manager.get_config(None)
        
        # 保存主要配置部分
        sections_to_save = ['api', 'storage', 'generation', 'ui', 'system']
        
        # 创建用户配置JSON对象
        user_config = {}
        
        for section in sections_to_save:
            if section in global_config:
                # 直接复制配置部分
                user_config[section] = global_config[section]
                    
        # 保存整个配置JSON
        self.save_user_config_json(self.current_user['id'], user_config)
        
        logger.info(f"用户 {self.current_user['username']} 初始配置已创建")
        
    def _flatten_config(self, config, prefix=''):
        """将嵌套配置扁平化为键值对
        
        Args:
            config: 配置字典
            prefix: 键前缀
            
        Returns:
            dict: 扁平化的配置字典
        """
        result = {}
        for key, value in config.items():
            new_key = f"{prefix}.{key}" if prefix else key
            if isinstance(value, dict):
                result.update(self._flatten_config(value, new_key))
            else:
                result[new_key] = value
        return result
    
    def get_password_md5(self, password):
        """获取密码的MD5加密值
        
        Args:
            password: 密码
            
        Returns:
            str: MD5加密值
        """
        return hashlib.md5(password.encode()).hexdigest()
