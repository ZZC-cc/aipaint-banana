import os
import json
import base64
import requests
from ..utils.config_utils import ConfigManager
from .ai_assistant import AIAssistant

class ImageGenerationClient:
    """图像生成API客户端"""
    
    def __init__(self, config_manager=None):
        """初始化API客户端
        
        Args:
            config_manager: 配置管理器实例
        """
        if config_manager is None:
            config_manager = ConfigManager()
            
        self.config_manager = config_manager
        self.config = config_manager.get_config('api.image_generation')
        
        # 创建AI助手实例用于翻译
        self.ai_assistant = AIAssistant(config_manager)
        
    def _get_headers(self):
        """获取API请求头
        
        Returns:
            dict: 请求头字典
        """
        api_key = self.config.get('api_key')
        if not api_key:
            raise ValueError("API密钥未配置")
            
        return {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def text_to_image(self, prompt, model=None, size=None):
        """文本生成图像
        
        Args:
            prompt: 提示词
            model: 模型名称，如果为None则使用配置中的模型
            size: 图片尺寸，格式为"宽x高"，例如"1024x1024"
            
        Returns:
            list: 生成的图像数据列表 (Base64编码)
        """
        if not model:
            model = self.config.get('model', 'gemini-2.5-flash-image-preview')
            
        base_url = self.config.get('base_url', 'https://api.gpt.ge')
        url = f"{base_url}/v1/images/generations"
        
        # 翻译提示词为英文
        english_prompt = self.ai_assistant.translate_to_english(prompt)
        if not english_prompt:
            print("翻译提示词失败，将使用原始提示词")
            english_prompt = prompt
        else:
            print(f"原始提示词: {prompt}")
            print(f"翻译后提示词: {english_prompt}")
        
        # 准备请求负载
        payload = {
            "model": model,
            "prompt": english_prompt
        }
        
        # 添加尺寸参数（如果提供）
        if size:
            try:
                width, height = map(int, size.split('x'))
                payload["size"] = f"{width}x{height}"
                print(f"设置图片尺寸: {size}")
            except ValueError:
                print(f"无效的尺寸格式: {size}，将使用默认尺寸")
                payload["size"] = "1024x1024"
        else:
            # 默认尺寸
            payload["size"] = "1024x1024"
            print("使用默认尺寸: 1024x1024")
            
        # 打印完整的API请求参数
        print(f"API请求参数: {json.dumps(payload, ensure_ascii=False)}")
        
        try:
            response = requests.post(url, headers=self._get_headers(), json=payload)
            response.raise_for_status()
            
            result = response.json()
            return [item.get('b64_json') for item in result.get('data', [])]
        except requests.exceptions.RequestException as e:
            print(f"API请求出错: {e}")
            if hasattr(e, 'response') and e.response:
                print(f"响应状态码: {e.response.status_code}")
                print(f"响应内容: {e.response.text}")
            return []
    
    def image_to_image(self, image_urls, prompt, model=None, size=None):
        """图像编辑（图生图）
        
        Args:
            image_urls: 图片URL列表 (最多6张)
            prompt: 提示词
            model: 模型名称，如果为None则使用配置中的模型
            size: 图片尺寸，格式为"宽x高"，例如"1024x1024"
            
        Returns:
            list: 生成的图像数据列表 (Base64编码)
        """
        if not image_urls:
            raise ValueError("至少需要一张图片")
            
        if len(image_urls) > 6:
            raise ValueError("最多支持6张图片")
            
        if not model:
            model = self.config.get('model', 'gemini-2.5-flash-image-preview')
            
        base_url = self.config.get('base_url', 'https://api.gpt.ge')
        url = f"{base_url}/v1/images/edits"
        
        # 准备multipart/form-data请求
        files = []
        for i, image_url in enumerate(image_urls):
            try:
                # 从URL下载图片
                image_response = requests.get(image_url)
                image_response.raise_for_status()
                
                # 添加到文件列表
                files.append(
                    ('image', (f'image{i}.jpg', image_response.content, 'image/jpeg'))
                )
            except Exception as e:
                print(f"下载图片出错 ({image_url}): {e}")
                return []
        
        # 翻译提示词为英文
        english_prompt = self.ai_assistant.translate_to_english(prompt)
        if not english_prompt:
            print("翻译提示词失败，将使用原始提示词")
            english_prompt = prompt
        else:
            print(f"原始提示词: {prompt}")
            print(f"翻译后提示词: {english_prompt}")
            
        # 添加其他表单字段
        data = {
            'prompt': english_prompt,
            'model': model
        }
        
        # 添加尺寸参数（如果提供）
        if size:
            try:
                width, height = map(int, size.split('x'))
                data["size"] = f"{width}x{height}"
                print(f"设置图片尺寸: {size}")
            except ValueError:
                print(f"无效的尺寸格式: {size}，将使用默认尺寸")
                data["size"] = "1024x1024"
        else:
            # 默认尺寸
            data["size"] = "1024x1024"
            print("使用默认尺寸: 1024x1024")
            
        # 打印完整的API请求参数
        print(f"API请求参数: {json.dumps(data, ensure_ascii=False)} 和 {len(files)} 个文件")
        
        try:
            response = requests.post(
                url, 
                headers={"Authorization": f"Bearer {self.config.get('api_key')}"}, 
                data=data,
                files=files
            )
            response.raise_for_status()
            
            result = response.json()
            return [item.get('b64_json') for item in result.get('data', [])]
        except requests.exceptions.RequestException as e:
            print(f"API请求出错: {e}")
            if hasattr(e, 'response') and e.response:
                print(f"响应状态码: {e.response.status_code}")
                print(f"响应内容: {e.response.text}")
            return []
    
    def update_config(self):
        """更新配置"""
        self.config = self.config_manager.get_config('api.image_generation')
