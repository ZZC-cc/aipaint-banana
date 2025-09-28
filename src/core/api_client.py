import os
import json
import base64
import requests
import logging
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
    
    def text_to_image(self, prompt, model=None, size=None, n=1):
        """文本生成图像
        
        Args:
            prompt: 提示词
            model: 模型名称，如果为None则使用配置中的模型
            size: 图片尺寸，格式为"宽x高"，例如"1024x1024"
            n: 生成图片数量，默认为1
            
        Returns:
            list: 生成的图像数据列表 (Base64编码)
        """
        logger = logging.getLogger(__name__)
        if not model:
            model = self.config.get('model', 'gemini-2.5-flash-image-preview')
            
        base_url = self.config.get('base_url', 'https://api.gpt.ge')
        url = f"{base_url}/v1/images/generations"
        logger.info(f"Image generation using base_url: {base_url}, url: {url}, model: {model}, n: {n}")
        
        # 翻译提示词为英文
        english_prompt = self.ai_assistant.translate_to_english(prompt)
        if not english_prompt:
            print("翻译提示词失败，将使用原始提示词")
            english_prompt = prompt
        else:
            print(f"原始提示词: {prompt}")
            print(f"翻译后提示词: {english_prompt}")
        
        # 准备标准图像生成负载
        payload = {
            "model": model,
            "prompt": english_prompt,
            "n": n,
            "response_format": "b64_json"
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
            payload["size"] = "1024x1024"
            print("使用默认尺寸: 1024x1024")
        
        # 打印完整的API请求参数
        print(f"API请求参数: {json.dumps(payload, ensure_ascii=False)}")
        logger.info(f"Request payload: {payload}")
        
        try:
            headers = {"Authorization": f"Bearer {self.config.get('api_key')}", "Content-Type": "application/json"}
            response = requests.post(url, headers=headers, json=payload)
            print(f"Response status: {response.status_code}")
            print(f"Response text: {response.text[:1000]}")  # 打印前1000字符
            response.raise_for_status()
            
            result = response.json()
            logger.info(f"Full API response: {result}")
            
            images = []
            
            # 调试：打印API响应的所有键
            logger.info(f"API response keys: {list(result.keys())}")
            
            # 尝试多种可能的响应格式
            image_data = None
            
            # 格式1: 标准OpenAI格式，包含data字段
            if 'data' in result:
                image_data = result['data']
                logger.info(f"Found 'data' field with {len(image_data)} items")
            # 格式2: 直接包含图片数据
            elif 'images' in result:
                image_data = result['images']
                logger.info(f"Found 'images' field with {len(image_data)} items")
            # 格式3: 响应本身就是图片数据数组
            elif isinstance(result, list):
                image_data = result
                logger.info(f"Response is a list with {len(image_data)} items")
            # 格式4: 直接包含b64_json字段
            elif 'b64_json' in result:
                image_data = [result]
                logger.info("Found direct 'b64_json' field")
            # 格式5: 直接包含url字段
            elif 'url' in result:
                image_data = [result]
                logger.info("Found direct 'url' field")
            # 格式6: 响应本身就是base64字符串
            elif isinstance(result, str):
                image_data = [result]
                logger.info("Response is a direct base64 string")
                logger.info(f"Direct base64 string length: {len(result)}")
                # 只打印前50个字符和后50个字符，避免日志过长
                if len(result) > 100:
                    logger.info(f"Direct base64 preview: {result[:50]}...{result[-50:]}")
                else:
                    logger.info(f"Direct base64: {result}")
            
            if image_data:
                for i, item in enumerate(image_data):
                    # 如果item是字符串，直接作为base64数据
                    if isinstance(item, str):
                        if item.startswith('data:image/'):
                            # 处理data URI格式
                            b64 = item.split(',')[1] if ',' in item else item
                            logger.info(f"Image {i} is data URI, extracted base64 length: {len(b64)}")
                            images.append(b64)
                        elif len(item) > 100 and ('/' in item or '+' in item or '=' in item):
                            # 直接作为base64数据（长度较长且包含base64特征字符）
                            logger.info(f"Image {i} is direct base64 string, length: {len(item)}")
                            # 只打印前50个字符和后50个字符，避免日志过长
                            if len(item) > 100:
                                logger.info(f"Image {i} base64 preview: {item[:50]}...{item[-50:]}")
                            else:
                                logger.info(f"Image {i} base64: {item}")
                            images.append(item)
                        else:
                            # 可能是其他格式的字符串，尝试作为base64处理
                            logger.info(f"Image {i} is string, treating as base64, length: {len(item)}")
                            images.append(item)
                    # 如果item是字典，提取b64_json或url
                    elif isinstance(item, dict):
                        # 调试：打印完整item内容
                        logger.info(f"Image {i} full item: {item}")
                        # 调试：打印item的所有键
                        logger.info(f"Image {i} item keys: {list(item.keys())}")
                        
                        b64 = item.get('b64_json')
                        if b64:
                            logger.info(f"Image {i} b64_json length: {len(b64)}")
                            # 只打印前50个字符和后50个字符，避免日志过长
                            if len(b64) > 100:
                                logger.info(f"Image {i} b64_json preview: {b64[:50]}...{b64[-50:]}")
                            else:
                                logger.info(f"Image {i} b64_json preview: {b64}")
                            images.append(b64)
                        else:
                            url = item.get('url')
                            if url:
                                # 清理URL，去除可能存在的反引号
                                clean_url = url.strip().strip('`').strip()
                                try:
                                    image_response = requests.get(clean_url)
                                    image_response.raise_for_status()
                                    image_bytes = image_response.content
                                    b64_image = base64.b64encode(image_bytes).decode('utf-8')
                                    logger.info(f"Downloaded and converted image {i} from URL to base64, length: {len(b64_image)}")
                                    images.append(b64_image)
                                except Exception as e:
                                    logger.error(f"Failed to download image from URL for image {i}: {e}")
                                    logger.warning(f"No b64_json or url for image {i}")
                            else:
                                # 检查其他可能的图片数据字段
                                alt_b64 = item.get('image') or item.get('base64') or item.get('data')
                                if alt_b64:
                                    logger.info(f"Found alternative b64 field ' {alt_b64[:50]}... ' for image {i}")
                                    images.append(alt_b64)
                                else:
                                    logger.warning(f"No b64_json or url or alternative field for image {i}")
                    else:
                        logger.warning(f"Unexpected data type for image {i}: {type(item)}")
            else:
                logger.warning("No image data found in API response")
                # 调试：打印整个响应结构
                logger.info(f"Full response structure: {result}")
            
            logger.info(f"Extracted {len(images)} images from API response")
            return images
        except requests.exceptions.RequestException as e:
            print(f"API请求出错: {e}")
            logger.error(f"API request error: {e}")
            if hasattr(e, 'response') and e.response:
                print(f"响应状态码: {e.response.status_code}")
                print(f"响应内容: {e.response.text}")
                logger.error(f"Response status: {e.response.status_code}, content: {e.response.text}")
            return []
    
    def image_to_image(self, image_urls, prompt, model=None, size=None, n=1):
        """图像编辑（图生图）
        
        Args:
            image_urls: 图片URL列表 (最多6张)
            prompt: 提示词
            model: 模型名称，如果为None则使用配置中的模型
            size: 图片尺寸，格式为"宽x高"，例如"1024x1024"
            n: 生成图片数量，默认为1
            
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
            'model': model,
            'n': n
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
                headers={"Authorization": f"Bearer {self.config.get('api_key')}" }, 
                data=data,
                files=files
            )
            print(f"Response status: {response.status_code}")
            print(f"Response text: {response.text[:1000]}")  # 打印前1000字符
            response.raise_for_status()
            
            result = response.json()
            logger = logging.getLogger(__name__)
            logger.info(f"Full API response: {result}")
            
            images = []
            
            # 调试：打印API响应的所有键
            logger.info(f"API response keys: {list(result.keys())}")
            
            # 尝试多种可能的响应格式
            image_data = None
            
            # 格式1: 标准OpenAI格式，包含data字段
            if 'data' in result:
                image_data = result['data']
                logger.info(f"Found 'data' field with {len(image_data)} items")
            # 格式2: 直接包含图片数据
            elif 'images' in result:
                image_data = result['images']
                logger.info(f"Found 'images' field with {len(image_data)} items")
            # 格式3: 响应本身就是图片数据数组
            elif isinstance(result, list):
                image_data = result
                logger.info(f"Response is a list with {len(image_data)} items")
            # 格式4: 直接包含b64_json字段
            elif 'b64_json' in result:
                image_data = [result]
                logger.info("Found direct 'b64_json' field")
            # 格式5: 直接包含url字段
            elif 'url' in result:
                image_data = [result]
                logger.info("Found direct 'url' field")
            # 格式6: 响应本身就是base64字符串
            elif isinstance(result, str):
                image_data = [result]
                logger.info("Response is a direct base64 string")
            
            if image_data:
                for i, item in enumerate(image_data):
                    # 如果item是字符串，直接作为base64数据
                    if isinstance(item, str):
                        if item.startswith('data:image/'):
                            # 处理data URI格式
                            b64 = item.split(',')[1] if ',' in item else item
                            logger.info(f"Image {i} is data URI, extracted base64 length: {len(b64)}")
                            images.append(b64)
                        elif len(item) > 100 and ('/' in item or '+' in item or '=' in item):
                            # 直接作为base64数据（长度较长且包含base64特征字符）
                            logger.info(f"Image {i} is direct base64 string, length: {len(item)}")
                            # 只打印前50个字符和后50个字符，避免日志过长
                            if len(item) > 100:
                                logger.info(f"Image {i} base64 preview: {item[:50]}...{item[-50:]}")
                            else:
                                logger.info(f"Image {i} base64: {item}")
                            images.append(item)
                        else:
                            # 可能是其他格式的字符串，尝试作为base64处理
                            logger.info(f"Image {i} is string, treating as base64, length: {len(item)}")
                            images.append(item)
                    # 如果item是字典，提取b64_json或url
                    elif isinstance(item, dict):
                        # 调试：打印完整item内容
                        logger.info(f"Image {i} full item: {item}")
                        # 调试：打印item的所有键
                        logger.info(f"Image {i} item keys: {list(item.keys())}")
                        
                        b64 = item.get('b64_json')
                        if b64:
                            logger.info(f"Image {i} b64_json length: {len(b64)}")
                            # 只打印前50个字符和后50个字符，避免日志过长
                            if len(b64) > 100:
                                logger.info(f"Image {i} b64_json preview: {b64[:50]}...{b64[-50:]}")
                            else:
                                logger.info(f"Image {i} b64_json preview: {b64}")
                            images.append(b64)
                        else:
                            url = item.get('url')
                            if url:
                                # 清理URL，去除可能存在的反引号
                                clean_url = url.strip().strip('`').strip()
                                try:
                                    image_response = requests.get(clean_url)
                                    image_response.raise_for_status()
                                    image_bytes = image_response.content
                                    b64_image = base64.b64encode(image_bytes).decode('utf-8')
                                    logger.info(f"Downloaded and converted image {i} from URL to base64, length: {len(b64_image)}")
                                    images.append(b64_image)
                                except Exception as e:
                                    logger.error(f"Failed to download image from URL for image {i}: {e}")
                                    logger.warning(f"No b64_json or url for image {i}")
                            else:
                                # 检查其他可能的图片数据字段
                                alt_b64 = item.get('image') or item.get('base64') or item.get('data')
                                if alt_b64:
                                    logger.info(f"Found alternative b64 field ' {alt_b64[:50]}... ' for image {i}")
                                    images.append(alt_b64)
                                else:
                                    logger.warning(f"No b64_json or url or alternative field for image {i}")
                    else:
                        logger.warning(f"Unexpected data type for image {i}: {type(item)}")
            else:
                logger.warning("No image data found in API response")
                # 调试：打印整个响应结构
                logger.info(f"Full response structure: {result}")
            
            logger.info(f"Extracted {len(images)} images from API response")
        except requests.exceptions.RequestException as e:
            print(f"API请求出错: {e}")
            if hasattr(e, 'response') and e.response:
                print(f"响应状态码: {e.response.status_code}")
                print(f"响应内容: {e.response.text}")
            return []
        
        return images
    
    def update_config(self):
        """更新配置"""
        self.config = self.config_manager.get_config('api.image_generation')
