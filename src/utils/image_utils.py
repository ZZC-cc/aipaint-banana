import os
import base64
import uuid
from PIL import Image
from io import BytesIO

def resize_image(image_path, max_size=(1024, 1024)):
    """调整图片大小，保持比例
    
    Args:
        image_path: 图片路径
        max_size: 最大尺寸 (宽, 高)
        
    Returns:
        PIL.Image: 调整后的图片对象
    """
    try:
        img = Image.open(image_path)
        img.thumbnail(max_size, Image.Resampling.LANCZOS)
        return img
    except Exception as e:
        print(f"调整图片大小出错: {e}")
        return None

def convert_to_webp(image_path, output_path=None, quality=85):
    """将图片转换为WebP格式
    
    Args:
        image_path: 原图片路径
        output_path: 输出路径，如果为None则使用原文件名+.webp
        quality: 输出图片质量 (0-100)
        
    Returns:
        str: 输出文件路径
    """
    try:
        if output_path is None:
            filename, _ = os.path.splitext(image_path)
            output_path = f"{filename}.webp"
            
        img = Image.open(image_path)
        img.save(output_path, 'WEBP', quality=quality)
        return output_path
    except Exception as e:
        print(f"转换图片格式出错: {e}")
        return None

def image_to_base64(image_path):
    """将图片转换为Base64编码
    
    Args:
        image_path: 图片路径
        
    Returns:
        str: Base64编码的图片数据
    """
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode('utf-8')
    except Exception as e:
        print(f"图片转Base64出错: {e}")
        return None

def base64_to_image(base64_str, output_path=None):
    """将Base64编码转换为图片
    
    Args:
        base64_str: Base64编码的图片数据（可能包含data:image/png;base64,前缀）
        output_path: 输出路径，如果为None则生成临时文件名
        
    Returns:
        str: 输出文件路径
    """
    try:
        if output_path is None:
            temp_dir = os.path.join(os.getcwd(), 'temp')
            os.makedirs(temp_dir, exist_ok=True)
            output_path = os.path.join(temp_dir, f"{uuid.uuid4()}.png")
        
        # 清理base64字符串，去除可能的数据URI前缀
        if base64_str.startswith('data:image/'):
            # 找到base64,后面的部分
            base64_str = base64_str.split('base64,', 1)[1] if 'base64,' in base64_str else base64_str
        
        # 确保base64字符串长度是4的倍数，否则添加padding
        padding = len(base64_str) % 4
        if padding:
            base64_str += '=' * (4 - padding)
            
        img_data = base64.b64decode(base64_str)
        with open(output_path, 'wb') as f:
            f.write(img_data)
            
        return output_path
    except Exception as e:
        print(f"Base64转图片出错: {e}")
        return None

def create_thumbnail(image_path, size=(200, 200), output_path=None):
    """创建缩略图
    
    Args:
        image_path: 原图片路径
        size: 缩略图尺寸 (宽, 高)
        output_path: 输出路径，如果为None则生成临时文件名
        
    Returns:
        str: 输出文件路径
    """
    try:
        if output_path is None:
            filename, ext = os.path.splitext(image_path)
            output_path = f"{filename}_thumb{ext}"
            
        img = Image.open(image_path)
        img.thumbnail(size, Image.Resampling.LANCZOS)
        img.save(output_path)
        return output_path
    except Exception as e:
        print(f"创建缩略图出错: {e}")
        return None

def is_valid_image(file_path):
    """检查文件是否为有效的图片
    
    Args:
        file_path: 文件路径
        
    Returns:
        bool: 是否为有效图片
    """
    try:
        with Image.open(file_path) as img:
            img.verify()
        return True
    except:
        return False

def get_image_format(file_path):
    """获取图片格式
    
    Args:
        file_path: 文件路径
        
    Returns:
        str: 图片格式 (小写)
    """
    try:
        with Image.open(file_path) as img:
            return img.format.lower()
    except:
        return None
