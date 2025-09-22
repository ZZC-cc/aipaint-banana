import os
import uuid
import tos
import hashlib
from ..utils.config_utils import ConfigManager
from ..utils.db_utils import DatabaseManager
from .user_manager import UserManager

class StorageManager:
    """对象存储管理类，负责上传图片到TOS"""
    
    def __init__(self, config_manager=None):
        """初始化存储管理器
        
        Args:
            config_manager: 配置管理器实例
        """
        if config_manager is None:
            config_manager = ConfigManager()
            
        self.config_manager = config_manager
        self.config = config_manager.get_config('storage.tos')
        self.client = self._create_client()
        
        # 数据库管理器
        self.db_manager = DatabaseManager.get_instance()
        # 用户管理器
        self.user_manager = UserManager.get_instance()
        
    
    def _get_file_hash(self, file_path):
        """计算文件哈希值"""
        try:
            with open(file_path, 'rb') as f:
                file_hash = hashlib.md5()
                while chunk := f.read(8192):
                    file_hash.update(chunk)
                return file_hash.hexdigest()
        except:
            return None
    
    def _create_client(self):
        """创建TOS客户端
        
        Returns:
            tos.TosClientV2: TOS客户端实例
        """
        if not self.config:
            print("TOS配置不存在")
            return None
            
        access_key = self.config.get('access_key')
        secret_key = self.config.get('secret_key')
        endpoint = self.config.get('endpoint')
        region = self.config.get('region')
        
        if not all([access_key, secret_key, endpoint, region]):
            print("TOS配置不完整")
            return None
            
        try:
            return tos.TosClientV2(access_key, secret_key, endpoint, region)
        except Exception as e:
            print(f"创建TOS客户端出错: {e}")
            return None
    
    def upload_image(self, file_path, object_key=None, prefix=''):
        """上传图片到TOS
        
        Args:
            file_path: 本地图片路径
            object_key: 对象键名，如果为None则自动生成
            prefix: 对象键名前缀，默认为空
            
        Returns:
            str: 上传后的图片URL
        """
        if not self.client:
            print("TOS客户端未初始化")
            return None
            
        bucket_name = self.config.get('bucket_name')
        if not bucket_name:
            print("存储桶名称未配置")
            return None
            
        # 检查文件是否存在
        if not os.path.exists(file_path):
            print(f"文件不存在: {file_path}")
            return None
        
        # 计算文件哈希值
        file_hash = self._get_file_hash(file_path)
        if not file_hash:
            print(f"无法计算文件哈希值: {file_path}")
            return None
        
        # 检查数据库记录（1小时内重复上传）
        current_user = self.user_manager.get_current_user()
        if current_user and self.db_manager.config:
            user_id = current_user['id']
            # 检查1小时内是否有相同的文件哈希记录
            upload_record = self.db_manager.get_image_upload_record(user_id, file_hash)
            if upload_record:
                print(f"图片在1小时内已上传过，使用数据库URL: {upload_record['image_url']}")
                # 更新上传次数
                self.db_manager.add_image_upload_record(user_id, file_path, file_hash, 
                                                       upload_record['image_url'], 
                                                       upload_record['object_key'], 
                                                       upload_record['file_size'])
                return upload_record['image_url']
        
        # 如果未指定对象键名，则生成随机名称
        if object_key is None:
            file_ext = os.path.splitext(file_path)[1]
            # 添加前缀
            if prefix:
                object_key = f"{prefix}{uuid.uuid4()}{file_ext}"
            else:
                object_key = f"images/{uuid.uuid4()}{file_ext}"
            
        try:
            # 上传文件到TOS
            self.client.put_object_from_file(bucket_name, object_key, file_path)
            
            # 构建URL
            endpoint = self.config.get('endpoint')
            url = f"https://{bucket_name}.{endpoint}/{object_key}"
            print(f"文件上传成功: {url}")
            
            # 添加到数据库记录
            current_user = self.user_manager.get_current_user()
            if current_user and self.db_manager.config:
                user_id = current_user['id']
                file_size = os.path.getsize(file_path)
                self.db_manager.add_image_upload_record(user_id, file_path, file_hash, 
                                                       url, object_key, file_size)
                print(f"图片记录已保存到数据库")
            
            return url
        except tos.exceptions.TosClientError as e:
            print(f"客户端错误: {e.message}, 原因: {e.cause}")
            return None
        except tos.exceptions.TosServerError as e:
            print(f"服务端错误: 代码={e.code}, 请求ID={e.request_id}, 消息={e.message}, HTTP状态码={e.status_code}")
            return None
        except Exception as e:
            print(f"上传失败: {str(e)}")
            return None
    
    def upload_images(self, file_paths):
        """批量上传多张图片
        
        Args:
            file_paths: 本地图片路径列表
            
        Returns:
            list: 上传后的图片URL列表
        """
        urls = []
        for file_path in file_paths:
            url = self.upload_image(file_path)
            if url:
                urls.append(url)
        return urls
    
    def update_config(self):
        """更新配置"""
        self.config = self.config_manager.get_config('storage.tos')
        self.client = self._create_client()
        
    def get_upload_stats(self):
        """获取上传统计信息"""
        current_user = self.user_manager.get_current_user()
        if not current_user or not self.db_manager.config:
            return None
            
        try:
            user_id = current_user['id']
            # 查询用户的上传记录统计
            sql = """
            SELECT 
                COUNT(*) as total_uploads,
                SUM(upload_count) as total_count,
                SUM(file_size) as total_size,
                COUNT(DISTINCT file_hash) as unique_files
            FROM image_upload_records 
            WHERE user_id = %s
            """
            result = self.db_manager.execute_query(sql, (user_id,))
            if result:
                stats = result[0]
                return {
                    'total_uploads': stats['total_uploads'],
                    'total_count': stats['total_count'] or 0,
                    'total_size': stats['total_size'] or 0,
                    'unique_files': stats['unique_files']
                }
        except Exception as e:
            print(f"获取上传统计信息失败: {str(e)}")
        
        return None
