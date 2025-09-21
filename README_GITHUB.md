# AIPaint Banana 🎨🍌

一个基于Python开发的AI绘图软件，支持文生图和图生图功能，集成AI辅助提示词优化，具有优美的用户界面。

## ✨ 特性

- 🎨 **AI绘图功能**: 支持文生图和图生图
- 🤖 **AI辅助优化**: 集成AI提示词优化和创意建议
- 🖼️ **多图参考**: 支持上传最多6张参考图片
- 🎯 **用户友好**: 直观的图形界面，操作简单
- 🌙 **主题切换**: 支持浅色/深色主题
- 💾 **本地存储**: 用户配置和图片缓存管理

## 🛠️ 技术栈

- **Python 3.13**
- **PyQt6** - 图形用户界面
- **nano-banana API** - AI图像生成
- **DeepSeek API** - 文本AI辅助
- **MySQL** - 用户数据存储
- **TOS** - 对象存储服务

## 📦 安装

### 前置要求

- Python 3.13+
- MySQL 数据库
- nano-banana API 密钥
- DeepSeek API 密钥

### 1. 克隆项目

```bash
git clone https://github.com/your-username/aipaint-banana.git
cd aipaint-banana
```

### 2. 创建虚拟环境

```bash
python -m venv venv
```

### 3. 激活虚拟环境

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### 4. 安装依赖

```bash
pip install -r requirements.txt
```

### 5. 配置环境

复制配置文件模板：
```bash
cp config.yaml.example config.yaml
```

编辑 `config.yaml` 文件，填入您的API密钥和数据库配置：

```yaml
api:
  image_generation:
    api_key: your_nano_banana_api_key_here
  text_ai:
    api_key: your_deepseek_api_key_here

database:
  mysql:
    host: your_mysql_host
    username: your_mysql_username
    password: your_mysql_password
    database: ai_drawing
```

### 6. 初始化数据库

运行程序会自动创建所需的数据库表结构。

## 🚀 使用

### 启动程序

```bash
python main.py
```

或者使用批处理文件：
```bash
run.bat
```

### 基本操作

1. **登录系统** - 首次运行需要登录
2. **上传图片** - 点击"上传图片"按钮（最多6张）
3. **输入提示词** - 在提示词区域描述您想要的图像
4. **AI辅助** - 使用"✨ AI优化提示词"或"💡 AI创意建议"
5. **生成图像** - 点击生成按钮创建AI图像

## 📁 项目结构

```
aipaint-banana/
├── src/                 # 源代码目录
│   ├── core/           # 核心功能模块
│   ├── ui/            # 用户界面模块
│   ├── utils/         # 工具函数模块
│   └── data/          # 数据管理模块
├── config/             # 配置文件目录
├── resources/          # 资源文件
├── API文档/           # API文档
├── main.py            # 程序入口
├── requirements.txt    # 依赖列表
├── config.yaml.example # 配置文件模板
└── README.md          # 项目说明
```

## 🔧 开发

### 代码规范

- 遵循 PEP 8 代码风格
- 使用类型注解
- 添加适当的文档字符串

### 构建可执行文件

```bash
pyinstaller AIDraw.spec
```

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- [nano-banana](https://www.nano-banana.com/) - 提供AI图像生成API
- [DeepSeek](https://www.deepseek.com/) - 提供文本AIAPI
- [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) - 优秀的Python GUI框架

## 📞 支持

如有问题，请提交 [Issue](https://github.com/your-username/aipaint-banana/issues) 或联系开发团队。