# AIPaint Banana

基于Python开发的AI绘图软件，支持文生图和图生图功能，集成了AI辅助提示词优化和创意建议功能。

## 功能特点

- 优美干净的用户界面，布局合理
- 支持上传最多6张参考图片进行图生图创作
- AI优化生图提示词和AI提供生图创意功能
- 支持一次性生成多张效果图
- 图片预览和管理功能，支持放大查看和删除
- 完整的配置管理，支持自定义API密钥和模型

## 安装说明

### 环境要求

- Python 3.8+
- PyQt6
- Pillow
- 其他依赖库（见requirements.txt）

### 安装步骤

1. 创建并激活Python虚拟环境：

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

2. 安装依赖：

```bash
pip install -r requirements.txt
```

3. 配置API密钥和存储信息：

编辑`config.yaml`文件，填入您的API密钥和存储配置信息。

## 使用说明

1. 启动应用：

```bash
python main.py
```

2. 基本操作流程：

   - 选择创作模式（文生图/图生图）
   - 图生图模式下，上传参考图片（最多6张）
   - 输入提示词，或使用AI辅助功能优化提示词/获取创意建议
   - 设置生成参数（数量等）
   - 点击生成按钮
   - 查看、放大、保存生成结果

## 配置说明

配置文件`config.yaml`包含以下主要配置项：

```yaml
api:
  image_generation:
    api_key: "your_api_key_here"
    base_url: "https://api.gpt.ge"
    model: "gemini-2.5-flash-image-preview"
  text_ai:
    api_key: "your_text_ai_api_key"
    base_url: "https://ark.cn-beijing.volces.com/api/v3"
    model: "deepseek-v3-250324"
storage:
  tos:
    access_key: "your_access_key"
    secret_key: "your_secret_key"
    endpoint: "tos-cn-beijing.volces.com"
    region: "cn-beijing"
    bucket_name: "your_bucket_name"
```

您也可以通过应用界面中的"高级配置"按钮进行配置。

## 项目结构

```
ai_drawing_app/
├── main.py                  # 应用入口
├── config.yaml              # 配置文件
├── requirements.txt         # 依赖库列表
├── README.md                # 使用说明
├── assets/                  # 静态资源
├── src/
│   ├── ui/                  # 界面相关模块
│   ├── core/                # 核心功能模块
│   └── utils/               # 工具函数
└── temp/                    # 临时文件目录
```

## 注意事项

- 请确保您有有效的API密钥和对象存储配置
- 图片上传和生成可能需要一定时间，请耐心等待
- 生成的图片会临时保存在`temp`目录下，请及时保存重要的生成结果
