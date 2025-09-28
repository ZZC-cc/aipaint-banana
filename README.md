# AIPaint Banana 🎨🍌

一个基于Python开发的现代化AI绘图软件，支持文生图和图生图功能，集成AI辅助提示词优化，具有优美的用户界面和强大的功能特性。

## ✨ 核心特性

### 🎨 AI绘图功能
- **文生图**: 根据文本描述生成高质量图像
- **图生图**: 基于参考图片进行创意生成
- **多图参考**: 支持上传最多6张参考图片进行融合创作
- **批量生成**: 支持同时生成多张效果图

### 🤖 AI智能辅助
- **提示词优化**: AI智能优化用户输入的提示词
- **创意建议**: 根据主题生成创作灵感和建议
- **电商优化**: 专门针对电商图片的创意优化
- **智能翻译**: 自动中英文提示词翻译

### 🎯 用户体验
- **现代化界面**: 基于PyQt6的现代化用户界面
- **主题切换**: 支持浅色/深色主题切换
- **响应式设计**: 适配不同屏幕尺寸
- **操作简单**: 直观的图形界面，无需复杂学习

### 🔒 安全稳定
- **用户认证**: 完整的用户登录和权限管理
- **数据加密**: 敏感配置信息加密存储
- **自动更新**: 支持强制更新和版本管理
- **错误处理**: 完善的错误处理和恢复机制

## 🛠️ 技术架构

### 核心技术栈
- **Python 3.13+** - 后端开发语言
- **PyQt6** - 现代化图形用户界面
- **MySQL** - 用户数据和提示词管理
- **TOS对象存储** - 图片文件存储服务

### AI服务集成
- **nano-banana API** - 图像生成服务（Gemini-2.5-flash-image-preview）
- **DeepSeek API** - 文本AI辅助服务
- **火山引擎TOS** - 对象存储服务

### 开发工具
- **PyInstaller** - 应用打包工具
- **Pillow** - 图像处理库
- **Requests** - HTTP请求库
- **YAML** - 配置文件管理

## 📦 快速开始

### 环境要求
- Python 3.13 或更高版本
- MySQL 5.7+ 数据库
- 有效的API密钥（图像生成和文本AI）

### 安装步骤

1. **克隆项目**
```bash
git clone https://github.com/your-username/aipaint-banana.git
cd aipaint-banana
```

2. **创建虚拟环境**
```bash
python -m venv venv
```

3. **激活虚拟环境**
```bash
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

4. **安装依赖**
```bash
pip install -r requirements.txt
```

5. **配置环境**
```bash
# 复制配置文件模板
cp config.yaml.example config.yaml

# 编辑配置文件，填入您的API密钥和数据库配置
```

6. **初始化数据库**
```bash
# 运行程序会自动创建数据库表结构
python main.py
```

### 配置文件示例

```yaml
api:
  image_generation:
    api_key: "your_nano_banana_api_key"
    base_url: "https://api.gpt.ge"
    model: "gemini-2.5-flash-image-preview"
  text_ai:
    api_key: "your_deepseek_api_key"
    base_url: "https://ark.cn-beijing.volces.com/api/v3"
    model: "deepseek-v3-250324"

database:
  mysql:
    host: "localhost"
    username: "your_username"
    password: "your_password"
    database: "ai_drawing"

storage:
  tos:
    access_key: "your_tos_access_key"
    secret_key: "your_tos_secret_key"
    endpoint: "tos-cn-beijing.volces.com"
    region: "cn-beijing"
    bucket_name: "your_bucket_name"

ui:
  theme: "light"
  language: "zh_CN"

project:
  name: "AIPaint Banana"
  version: "1.2.1"
```

## 🚀 使用指南

### 启动应用

```bash
# 方式一：直接运行Python脚本
python main.py

# 方式二：使用批处理文件（Windows）
run.bat

# 方式三：打包后的可执行文件
AIPaint_Banana.exe
```

### 基本操作流程

1. **用户登录**
   - 首次运行需要创建用户账户
   - 支持记住密码功能
   - 安全的用户认证机制

2. **选择创作模式**
   - **文生图模式**: 仅通过文本描述生成图像
   - **图生图模式**: 上传参考图片进行创作

3. **输入创作内容**
   - 在提示词区域输入创作描述
   - 可上传最多6张参考图片
   - 使用AI辅助功能优化创作

4. **生成和查看结果**
   - 设置生成参数（数量、尺寸等）
   - 点击生成按钮开始创作
   - 实时查看生成进度和结果

### AI辅助功能

- **✨ AI优化提示词**: 智能优化用户输入的提示词
- **💡 AI创意建议**: 根据主题生成创作灵感
- **🛒 电商图片优化**: 专门针对电商场景的创意优化
- **🌐 智能翻译**: 自动处理中英文提示词

## 📁 项目结构

```
AIPaint-Banana/
├── src/                    # 源代码目录
│   ├── core/              # 核心业务逻辑
│   │   ├── api_client.py  # API客户端封装
│   │   ├── ai_assistant.py # AI辅助功能
│   │   ├── storage.py     # 存储管理
│   │   └── user_manager.py # 用户管理
│   ├── ui/               # 用户界面模块
│   │   ├── main_window.py # 主窗口
│   │   ├── login_dialog.py # 登录对话框
│   │   ├── config_dialog.py # 配置对话框
│   │   └── image_viewer.py # 图片查看器
│   ├── utils/            # 工具函数
│   │   ├── config_utils.py # 配置管理
│   │   ├── db_utils.py   # 数据库工具
│   │   ├── updater.py    # 更新管理
│   │   └── prompts_sync.py # 提示词同步
│   └── data/             # 数据管理
│       └── prompts.py    # 提示词数据
├── config/                # 配置文件
│   └── prompts.yaml      # 提示词配置
├── resources/            # 资源文件
│   ├── icon.png         # 应用图标
│   └── 3.ico            # Windows图标
├── scripts/              # 脚本工具
│   ├── add_update_to_db.py # 更新管理脚本
│   ├── init_prompts_to_db.py # 提示词初始化
│   └── encrypt_config.py # 配置加密
├── docs/                 # 文档目录
├── main.py              # 应用入口
├── requirements.txt     # 依赖列表
├── config.yaml          # 主配置文件
├── run.bat             # Windows启动脚本
└── build.bat           # 构建脚本
```

## 🔧 开发指南

### 代码规范
- 遵循 PEP 8 代码风格规范
- 使用类型注解提高代码可读性
- 添加完整的文档字符串
- 模块化设计，便于维护和扩展

### 开发环境设置

1. **安装开发依赖**
```bash
pip install -r requirements.txt
```

2. **配置开发环境**
```bash
# 使用开发配置文件
cp config_dev.yaml.example config_dev.yaml
```

3. **运行开发服务器**
```bash
python main.py
```

### 构建和打包

```bash
# 构建可执行文件
pyinstaller AIDraw.spec

# 或者使用构建脚本
build.bat
```

## 🔄 更新管理

### 自动更新功能
- 支持强制更新机制
- 版本检查和更新提示
- 安全的更新流程
- 更新失败恢复机制

### 版本管理
- 使用语义化版本控制
- 数据库版本记录
- 更新日志管理

## 🤝 贡献指南

我们欢迎各种形式的贡献！

### 报告问题
- 使用GitHub Issues报告bug或提出建议
- 提供详细的问题描述和复现步骤

### 提交代码
- Fork项目并创建功能分支
- 遵循代码规范
- 添加适当的测试
- 提交清晰的Pull Request

### 开发规范
- 保持代码简洁和可读性
- 添加必要的注释和文档
- 确保向后兼容性

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

感谢以下服务和框架的支持：

- [nano-banana](https://www.nano-banana.com/) - 提供高质量的AI图像生成API
- [DeepSeek](https://www.deepseek.com/) - 强大的文本AI服务
- [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) - 优秀的Python GUI框架
- [火山引擎](https://www.volcengine.com/) - 可靠的对象存储服务

## 📞 技术支持

### 文档资源
- [功能详细说明](docs/功能详细说明.md)
- [需求文档](docs/需求文档.md)
- [提示词管理说明](docs/提示词数据库化管理说明.md)

### 问题反馈
- GitHub Issues: [提交问题](https://github.com/your-username/aipaint-banana/issues)
- 邮箱支持: support@example.com
- 社区讨论: [Discord/论坛链接]

### 版本信息
- 当前版本: v1.2.1
- 最后更新: 2024年
- 支持平台: Windows 10/11, macOS, Linux

---

**AIPaint Banana** - 让AI创作变得更简单！ 🎨✨
