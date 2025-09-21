import os
import shutil
import time
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

def clean_temp_files(temp_dir='temp', max_age_hours=24):
    """
    清理临时文件夹中的旧文件
    
    Args:
        temp_dir: 临时文件夹路径
        max_age_hours: 文件最大保留时间（小时），默认24小时
    
    Returns:
        tuple: (清理的文件数量, 清理的总大小(字节))
    """
    try:
        # 确保临时文件夹存在
        if not os.path.exists(temp_dir):
            os.makedirs(temp_dir)
            logger.info(f"创建临时文件夹: {temp_dir}")
            return 0, 0
        
        # 计算截止时间
        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
        cutoff_timestamp = cutoff_time.timestamp()
        
        # 统计信息
        files_removed = 0
        total_size = 0
        
        # 遍历临时文件夹
        for filename in os.listdir(temp_dir):
            file_path = os.path.join(temp_dir, filename)
            
            # 检查是否为文件
            if os.path.isfile(file_path):
                # 获取文件修改时间
                file_mtime = os.path.getmtime(file_path)
                
                # 如果文件超过最大保留时间，则删除
                if file_mtime < cutoff_timestamp:
                    # 获取文件大小
                    file_size = os.path.getsize(file_path)
                    total_size += file_size
                    
                    # 删除文件
                    os.remove(file_path)
                    files_removed += 1
                    logger.debug(f"已删除临时文件: {filename} (大小: {file_size} 字节)")
            
            # 检查是否为空文件夹
            elif os.path.isdir(file_path):
                # 如果文件夹为空，则删除
                if not os.listdir(file_path):
                    os.rmdir(file_path)
                    logger.debug(f"已删除空文件夹: {filename}")
                # 否则递归清理
                else:
                    sub_files, sub_size = clean_temp_files(file_path, max_age_hours)
                    files_removed += sub_files
                    total_size += sub_size
        
        if files_removed > 0:
            logger.info(f"已清理 {files_removed} 个临时文件，共 {total_size/1024/1024:.2f} MB")
        
        return files_removed, total_size
    
    except Exception as e:
        logger.error(f"清理临时文件时出错: {str(e)}")
        return 0, 0

def get_temp_file_path(prefix='img_', suffix='.png'):
    """
    获取临时文件路径
    
    Args:
        prefix: 文件名前缀
        suffix: 文件扩展名
    
    Returns:
        str: 临时文件路径
    """
    # 确保临时文件夹存在
    temp_dir = 'temp'
    if not os.path.exists(temp_dir):
        os.makedirs(temp_dir)
    
    # 生成时间戳
    timestamp = int(time.time())
    
    # 生成临时文件名
    filename = f"{prefix}{timestamp}{suffix}"
    
    # 返回完整路径
    return os.path.join(temp_dir, filename)
