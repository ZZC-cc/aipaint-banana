import os
import requests
from ..utils.config_utils import ConfigManager
from ..utils.prompt_utils import PromptManager
from ..data.prompts import (
    OPTIMIZE_PROMPT_SYSTEM, CREATIVE_IDEAS_SYSTEM, 
    IMAGE_BASED_IDEAS_SYSTEM_SINGLE, IMAGE_BASED_IDEAS_SYSTEM_MULTIPLE,
    ECOMMERCE_IMAGE_SYSTEM, TRANSLATION_SYSTEM, USER_PROMPTS,
    get_system_prompt, get_user_prompt, validate_prompt_type
)

class AIAssistant:
    """AI辅助功能，用于提示词优化和创意建议"""
    
    def __init__(self, config_manager=None):
        """初始化AI辅助
        
        Args:
            config_manager: 配置管理器实例
        """
        if config_manager is None:
            config_manager = ConfigManager()
            
        self.config_manager = config_manager
        self.config = config_manager.get_config('api.text_ai')
        
        # 初始化提示词管理器
        self.prompt_manager = PromptManager()
    
    def optimize_prompt(self, original_prompt):
        """优化提示词
        
        Args:
            original_prompt: 原始提示词
            
        Returns:
            str: 优化后的提示词（中文）
        """
        prompt = get_user_prompt('optimize_prompt', original_prompt=original_prompt)
        system_prompt = get_system_prompt('optimize')
        return self._call_ai_model(prompt, system_prompt)
    
    def generate_creative_ideas(self, theme, count=3):
        """生成创意建议
        
        Args:
            theme: 创作主题
            count: 建议数量
            
        Returns:
            list: 创意建议列表（中文）
        """
        prompt = get_user_prompt('creative_ideas', theme=theme, count=count)
        system_prompt = get_system_prompt('creative')
        result = self._call_ai_model(prompt, system_prompt)
        if result:
            # 将结果分割为列表
            ideas = [idea.strip() for idea in result.strip().split('\n') if idea.strip()]
            return ideas[:count]  # 确保不超过请求的数量
        return []
    
    def _call_ai_model(self, prompt, system_prompt):
        """调用AI模型
        
        Args:
            prompt: 用户提示词
            system_prompt: 系统提示词
            
        Returns:
            str: AI回复内容
        """
        api_key = self.config.get('api_key')
        if not api_key:
            print("AI API密钥未配置")
            return None
            
        base_url = self.config.get('base_url', 'https://ark.cn-beijing.volces.com/api/v3')
        model_name = self.config.get('model', 'deepseek-v3-250324')
        
        try:
            # 初始化OpenAI客户端
            from openai import OpenAI
            client = OpenAI(
                base_url=base_url,
                api_key=api_key
            )
            
            # 调用AI模型
            completion = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ]
            )
            
            # 提取并返回回复内容
            return completion.choices[0].message.content
            
        except Exception as e:
            print(f"调用AI模型时出错: {str(e)}")
            return None
    
    def translate_to_english(self, text):
        """将文本翻译为英文，保留引号内的中文词汇
        
        Args:
            text: 要翻译的文本
            
        Returns:
            str: 翻译后的英文文本
        """
        # 先检查文本中是否包含引号内的中文
        import re
        
        # 提取所有引号内的内容（支持中文引号和英文引号）
        quoted_texts = []
        patterns = [r'"([^"]*)"', r"'([^']*)'", r'"([^"]*)"', r"'([^']*)'"]
        
        for pattern in patterns:
            matches = re.findall(pattern, text)
            quoted_texts.extend(matches)
        
        # 为每个引号内容创建唯一标记
        replacements = {}
        for i, quoted in enumerate(quoted_texts):
            if any('\u4e00' <= ch <= '\u9fff' for ch in quoted):  # 检查是否包含中文
                placeholder = f"__QUOTED_TEXT_{i}__"
                replacements[placeholder] = quoted
                # 替换原文中的引号内容为占位符
                text = text.replace(f'"{quoted}"', placeholder)
                text = text.replace(f"'{quoted}'", placeholder)
                text = text.replace(f'"{quoted}"', placeholder)
                text = text.replace(f"'{quoted}'", placeholder)
        
        # 如果没有引号内的中文，直接翻译
        if not replacements:
            prompt = get_user_prompt('translate', text=text)
            system_prompt = get_system_prompt('translation')
            result = self._call_ai_model(prompt, system_prompt)
            if result:
                # 去除可能的引号和多余的空白
                result = result.strip().strip('"\'')
            return result
        
        # 有引号内的中文，需要特殊处理
        prompt = get_user_prompt('translate_with_placeholders', text=text)
        system_prompt = get_system_prompt('translation')
        
        result = self._call_ai_model(prompt, system_prompt)
        if result:
            # 去除可能的引号和多余的空白
            result = result.strip().strip('"\'')
            
            # 将占位符替换回原来的中文，并加上引号
            for placeholder, original in replacements.items():
                result = result.replace(placeholder, f'"{original}"')
            
        return result
        
    def generate_image_based_ideas(self, image_urls, ecommerce_type=None):
        """基于图片生成创意提示词
        
        Args:
            image_urls: 图片URL列表
            ecommerce_type: 电商图片类型，如果不为None，则生成电商图片创意
            
        Returns:
            str: 基于图片生成的创意提示词
        """
        if not image_urls:
            return None
            
        # 使用视觉模型
        vision_model = "doubao-seed-1-6-vision-250815"
        
        # 如果指定了电商图片类型，则生成电商图片创意
        if ecommerce_type:
            system_prompt = get_system_prompt('ecommerce').replace("特定类型", f'"{ecommerce_type}"')
            user_text = get_user_prompt('ecommerce_image', type=ecommerce_type)
        # 根据图片数量调整提示词
        elif len(image_urls) == 1:
            system_prompt = get_system_prompt('image_single')
            user_text = get_user_prompt('image_based_single')
        else:
            system_prompt = get_system_prompt('image_multiple')
            user_text = get_user_prompt('image_based_multiple', count=len(image_urls))
        
        # 准备图片内容
        content = [
            {"type": "text", "text": user_text}
        ]
        
        # 添加所有图片（最多6张）
        for i, url in enumerate(image_urls[:6]):
            content.append({
                "type": "image_url",
                "image_url": {"url": url}
            })
        
        try:
            # 初始化OpenAI客户端
            from openai import OpenAI
            
            # 使用text_ai的配置，但替换模型名称
            api_key = self.config.get('api_key')
            base_url = self.config.get('base_url', 'https://ark.cn-beijing.volces.com/api/v3')
            
            client = OpenAI(
                base_url=base_url,
                api_key=api_key
            )
            
            # 调用视觉模型
            completion = client.chat.completions.create(
                model=vision_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": content}
                ]
            )
            
            # 提取并返回回复内容
            return completion.choices[0].message.content
            
        except Exception as e:
            print(f"调用视觉模型出错: {str(e)}")
            return None
    
    def update_config(self):
        """更新配置"""
        self.config = self.config_manager.get_config('api.text_ai')
    
    def get_prompt_info(self):
        """获取所有提示词类型的信息
        
        Returns:
            dict: 包含所有提示词类型信息的字典
        """
        from ..data.prompts import get_prompt_info
        return get_prompt_info()
    
    def validate_prompt_type(self, prompt_type, is_system=True):
        """验证提示词类型是否有效
        
        Args:
            prompt_type: 提示词类型
            is_system: 是否为系统提示词
            
        Returns:
            bool: 类型是否有效
        """
        return validate_prompt_type(prompt_type, is_system)
