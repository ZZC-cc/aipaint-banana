import os
import uuid
import tos
import hashlib
import json
from ..utils.config_utils import ConfigManager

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
        
        # 图片缓存文件路径
        self.cache_file = os.path.join(os.getcwd(), 'image_cache.json')
        # 加载图片缓存
        self.image_cache = self._load_image_cache()
        
    def _load_image_cache(self):
        """加载图片缓存"""
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def _save_image_cache(self):
        """保存图片缓存"""
        try:
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.image_cache, f, ensure_ascii=False, indent=2)
        except:
            pass
    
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
        
        # 检查文件是否已经在缓存中
        file_hash = self._get_file_hash(file_path)
        if file_hash and file_hash in self.image_cache:
            cached_info = self.image_cache[file_hash]
            # 检查缓存文件是否仍然存在
            if os.path.exists(cached_info['path']):
                print(f"图片已存在，使用缓存URL: {cached_info['url']}")
                return cached_info['url']
            else:
                # 缓存文件不存在，从缓存中移除
                del self.image_cache[file_hash]
        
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
            
            # 添加到缓存
            if file_hash:
                self.image_cache[file_hash] = {
                    'path': file_path,
                    'url': url,
                    'object_key': object_key,
                    'size': os.path.getsize(file_path),
                    'timestamp': os.path.getmtime(file_path)
                }
                self._save_image_cache()
            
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
        
    def clear_cache(self):
        """清空图片缓存"""
        self.image_cache = {}
        self._save_image_cache()
        print("图片缓存已清空")
    
    def get_cache_stats(self):
        """获取缓存统计信息"""
        return {
            'total_images': len(self.image_cache),
            'total_size': sum(info['size'] for info in self.image_cache.values()),
            'saved_uploads': len(self.image_cache)  # 节省的上传次数
        }
