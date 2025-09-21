# 多模态AI

# 使用此指令前，请确保安装必要的Python库，例如使用以下命令安装：
# pip install openai

import os
from openai import OpenAI

def call_multimodal_model(api_key, base_url, model_name, image_url, prompt):
    """
    title: 多模态模型图像分析
    description: 使用OpenAI API调用多模态模型，分析图像并根据% prompt %获取回复。
    inputs: 
        - api_key (str): OpenAI API密钥，eg: "sk-xxxxxxxxxxxx"
        - base_url (str): API基础URL，eg: "https://ark.cn-beijing.volces.com/api/v3"
        - model_name (str): 模型名称，eg: "doubao-1-5-thinking-vision-pro-250428"
        - image_url (str): 图片URL链接，eg: "https://example.com/image.jpg"
        - prompt (str): 向模型提问的文本，eg: "这张图片里有什么？"
    outputs: 
        - response_text (str): 模型的回复文本，eg: "图片中显示了一座山脉的风景。"
    """
    
    # 验证输入参数
    if not api_key or not isinstance(api_key, str):
        raise ValueError("API密钥不能为空且必须是字符串")
    
    if not base_url or not isinstance(base_url, str):
        raise ValueError("基础URL不能为空且必须是字符串")
        
    if not model_name or not isinstance(model_name, str):
        raise ValueError("模型名称不能为空且必须是字符串")
        
    if not image_url or not isinstance(image_url, str):
        raise ValueError("图片URL不能为空且必须是字符串")
        
    if not prompt or not isinstance(prompt, str):
        raise ValueError("提示词不能为空且必须是字符串")
    
    try:
        # 初始化OpenAI客户端
        client = OpenAI(
            base_url=base_url,
            api_key=api_key,
        )
        
        # 创建请求
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": image_url
                            },
                        },
                        {"type": "text", "text": prompt},
                    ],
                }
            ],
        )
        
        # 提取并返回回复文本
        return response.choices[0].message.content
        
    except Exception as e:
        raise Exception(f"调用API时出错: {str(e)}")

# 文本AI
import os
from openai import OpenAI

from typing import *
try:
    from xbot.app.logging import trace as print
except:
    from xbot import print


def call_ai_model(prompt, system_prompt="你是人工智能助手", api_key=None, 
                 model_name="deepseek-v3-250324", 
                 api_base_url="https://ark.cn-beijing.volces.com/api/v3"):
    """
    title: 自定义参数调用AI模型
    description: 通过OpenAI客户端调用指定的AI模型，发送 %prompt% 并获取AI回复内容，支持自定义API密钥、模型名称和API URL。
    inputs: 
        - prompt (str): 用户提问内容，eg: "如何提高工作效率？"
        - system_prompt (str): 系统提示词，定义AI角色，eg: "你是一位效率专家"
        - api_key (str): OpenAI API密钥，不提供则尝试从环境变量获取，eg: "sk-xxxx"
        - model_name (str): 模型名称，eg: "deepseek-v3-250324"
        - api_base_url (str): API基础URL，eg: "https://ark.cn-beijing.volces.com/api/v3"
    outputs: 
        - response (str): AI模型的回复内容，eg: "提高工作效率的方法有..."
    """
    
    # 如果未提供API密钥，尝试从环境变量获取
    if not api_key:
        api_key = os.environ.get("ARK_API_KEY")
        if not api_key:
            raise ValueError("未提供API密钥，且环境变量ARK_API_KEY未设置")
    
    try:
        # 初始化OpenAI客户端
        client = OpenAI(
            base_url=api_base_url,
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
        raise Exception(f"调用AI模型时出错: {str(e)}")

