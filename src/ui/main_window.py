import os
import base64
import tempfile
import time
from functools import partial
from PIL import Image
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QPushButton, QLabel, QLineEdit, QSpinBox, QTextEdit,
    QGroupBox, QFileDialog, QMessageBox, QProgressBar, QComboBox,
    QFrame, QApplication, QGraphicsOpacityEffect
)
from .ecommerce_dialog import EcommerceImageTypeDialog
from .creative_dialog import CreativeDialog
from .login_dialog import LoginDialog
from .profile_dialog import ProfileDialog
from .user_info_widget import UserInfoWidget
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QIcon, QPixmap, QColor, QPalette

from ..utils.config_utils import ConfigManager
from ..utils.image_utils import is_valid_image, create_thumbnail, base64_to_image
from ..utils.file_utils import clean_temp_files, get_temp_file_path
from ..utils.animation_utils import AnimationUtils
from ..core.storage import StorageManager
from ..core.api_client import ImageGenerationClient
from ..core.ai_assistant import AIAssistant
from ..core.user_manager import UserManager
from .image_viewer import ImageViewer, ThumbnailScrollArea
from .config_dialog import ConfigDialog


class GenerationThread(QThread):
    """图像生成线程，避免生成过程中界面卡顿"""
    
    # 自定义信号
    progress_updated = pyqtSignal(int)  # 进度更新信号
    image_generated = pyqtSignal(str)  # 单张图片生成完成信号，传递生成的单张图像数据
    generation_complete = pyqtSignal(list)  # 生成完成信号，传递生成的图像数据列表
    generation_error = pyqtSignal(str)  # 生成错误信号
    
    def __init__(self, mode, prompt, image_urls=None, count=1, client=None, size=None):
        """初始化生成线程
        
        Args:
            mode: 生成模式 ('text_to_image' 或 'image_to_image')
            prompt: 提示词
            image_urls: 图片URL列表 (仅在image_to_image模式下使用)
            count: 生成数量
            client: ImageGenerationClient实例
            size: 图片尺寸，格式为"宽x高"，例如"1024x1024"
        """
        super().__init__()
        self.mode = mode
        self.prompt = prompt
        self.image_urls = image_urls or []
        self.count = count
        self.client = client
        self.size = size
    
    def run(self):
        """线程运行函数"""
        try:
            if self.mode == 'text_to_image':
                # 文本生成图像
                results = []
                for i in range(self.count):
                    progress = int((i / self.count) * 90)  # 留出10%用于最终处理
                    self.progress_updated.emit(progress)
                    result = self.client.text_to_image(self.prompt, size=self.size)
                    if result and len(result) > 0:
                        # 发送单张图片生成完成信号
                        for image_data in result:
                            self.image_generated.emit(image_data)
                            results.append(image_data)
                self.progress_updated.emit(100)
                self.generation_complete.emit(results)
            elif self.mode == 'image_to_image':
                # 图像编辑（图生图）
                if not self.image_urls:
                    self.generation_error.emit("未提供图片URL")
                    return
                    
                results = []
                for i in range(self.count):
                    progress = int((i / self.count) * 90)  # 留出10%用于最终处理
                    self.progress_updated.emit(progress)
                    result = self.client.image_to_image(self.image_urls, self.prompt, size=self.size)
                    if result and len(result) > 0:
                        # 发送单张图片生成完成信号
                        for image_data in result:
                            self.image_generated.emit(image_data)
                            results.append(image_data)
                self.progress_updated.emit(100)
                self.generation_complete.emit(results)
        except Exception as e:
            self.generation_error.emit(str(e))


class MainWindow(QMainWindow):
    """主窗口"""
    
    def __init__(self):
        """初始化主窗口"""
        super().__init__()
        
        # 初始化配置管理器
        self.config_manager = ConfigManager()
        
        # 初始化存储管理器
        self.storage_manager = StorageManager(self.config_manager)
        
        # 初始化API客户端
        self.api_client = ImageGenerationClient(self.config_manager)
        
        # 初始化AI辅助
        self.ai_assistant = AIAssistant(self.config_manager)
        
        # 初始化用户管理器
        self.user_manager = UserManager.get_instance()
        
        # 存储上传的图片路径
        self.uploaded_images = []
        
        # 存储生成的图片数据
        self.generated_images = []
        
        # 设置窗口属性
        config = self.config_manager.get_config()
        project_name = config.get('project', {}).get('name', 'AIPaint Banana')
        self.setWindowTitle(project_name)
        self.setMinimumSize(1280, 900)
        self.resize(1280, 900)
        
        # 设置窗口图标
        try:
            self.setWindowIcon(QIcon("resources/icon.png"))
        except:
            pass  # 如果图标不存在，忽略错误
        
        # 当前主题
        self.current_theme = self.config_manager.get_config('ui.theme') or 'light'
        
        # 清理临时文件
        try:
            self.clean_temp_files()
            
            # 设置定时器，定期清理临时文件
            self.cleanup_timer = QTimer(self)
            self.cleanup_timer.timeout.connect(self.clean_temp_files)
            # 每小时检查一次
            self.cleanup_timer.start(60 * 60 * 1000)
        except Exception as e:
            print(f"设置临时文件清理失败: {e}")
        
        # 创建界面
        self.init_ui()
        
        # 显示登录对话框
        QTimer.singleShot(500, self.show_login_dialog)
    
    def init_ui(self):
        """初始化界面"""
        # 创建中央小部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主布局
        main_layout = QVBoxLayout(central_widget)
        
        # 创建标题栏布局
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(10, 5, 10, 5)
        
        # 创建主题切换按钮（移动到最前面）
        self.theme_button = QPushButton()
        self.theme_button.setFixedSize(32, 32)
        self.theme_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                border-radius: 16px;
                padding: 0;
                icon-size: 20px;
            }
            QPushButton:hover {
                background-color: rgba(0, 0, 0, 0.1);
            }
        """)
        # 根据当前主题设置图标
        if self.current_theme == 'dark':
            self.theme_button.setIcon(QIcon("resources/light_mode.png"))
            self.theme_button.setToolTip("切换到浅色主题")
        else:
            self.theme_button.setIcon(QIcon("resources/dark_mode.png"))
            self.theme_button.setToolTip("切换到深色主题")
        self.theme_button.clicked.connect(self.toggle_theme)
        header_layout.addWidget(self.theme_button)
        
        # 添加一点间距
        header_layout.addSpacing(10)
        
        # 创建标题标签
        config = self.config_manager.get_config()
        project_name = config.get('project', {}).get('name', 'AIPaint Banana')
        title_label = QLabel(project_name)
        title_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #2196F3;")
        header_layout.addWidget(title_label)
        
        # 添加伸缩项
        header_layout.addStretch()
        
        # 创建用户信息组件
        self.user_info_widget = UserInfoWidget()
        self.user_info_widget.login_clicked.connect(self.show_login_dialog)
        self.user_info_widget.logout_clicked.connect(self.logout_user)
        self.user_info_widget.profile_clicked.connect(self.show_profile_dialog)
        header_layout.addWidget(self.user_info_widget)
        
        # 添加标题栏到主布局
        main_layout.addLayout(header_layout)
        
        # 添加分隔线
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        separator.setStyleSheet("background-color: #E0E0E0; max-height: 1px; margin-bottom: 10px;")
        main_layout.addWidget(separator)
        
        # 创建上部布局
        top_layout = QHBoxLayout()
        
        # 创建左侧图片上传区域
        self.upload_group = QGroupBox("图片上传 (最多6张)")
        upload_layout = QVBoxLayout()
        
        # 创建上传区域按钮布局
        upload_buttons_layout = QHBoxLayout()
        
        # 创建上传按钮
        self.upload_button = QPushButton("上传图片")
        self.upload_button.clicked.connect(self.upload_images)
        upload_buttons_layout.addWidget(self.upload_button)
        
        # 添加按钮布局到上传布局
        upload_layout.addLayout(upload_buttons_layout)
        
        # 创建图片计数标签
        self.image_count_label = QLabel("已上传: 0/6")
        upload_layout.addWidget(self.image_count_label)
        
        # 创建上传图片缩略图区域
        self.upload_scroll_area = ThumbnailScrollArea()
        upload_layout.addWidget(self.upload_scroll_area)
        
        # 设置上传组布局
        self.upload_group.setLayout(upload_layout)
        
        # 添加到上部布局 - 增大上传图片区域的比例
        top_layout.addWidget(self.upload_group, 2)
        
        # 创建中部提示词和AI辅助区域
        prompt_group = QGroupBox("提示词")
        prompt_layout = QVBoxLayout()
        
        # 创建提示词标签
        prompt_label = QLabel("输入您的创作提示词:")
        prompt_label.setStyleSheet("font-weight: bold; margin-bottom: 5px;")
        prompt_layout.addWidget(prompt_label)
        
        # 创建提示词输入框
        self.prompt_edit = QTextEdit(self)
        self.prompt_edit.setObjectName("prompt_edit")  # 设置对象名，用于CSS选择器
        self.prompt_edit.setPlaceholderText("请输入详细的提示词...")
        self.prompt_edit.setMaximumHeight(120)  # 限制最大高度
        # 样式将在apply_theme中设置，这里不设置固定样式
        prompt_layout.addWidget(self.prompt_edit)
        
        # 创建创意功能区域
        creative_group = QGroupBox("创意功能")
        creative_layout = QVBoxLayout()
        
        # 创建第一行按钮（AI辅助）
        ai_button_layout = QHBoxLayout()
        
        # 创建优化提示词按钮
        self.optimize_button = QPushButton("✨ AI优化提示词")
        self.optimize_button.setStyleSheet("""
            QPushButton {
                background-color: #673AB7;
                color: white;
                border-radius: 4px;
                padding: 8px 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5E35B1;
            }
            QPushButton:pressed {
                background-color: #512DA8;
            }
        """)
        self.optimize_button.clicked.connect(self.optimize_prompt)
        ai_button_layout.addWidget(self.optimize_button)
        
        # 创建创意建议按钮
        self.suggest_button = QPushButton("💡 AI创意建议")
        self.suggest_button.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border-radius: 4px;
                padding: 8px 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
            QPushButton:pressed {
                background-color: #EF6C00;
            }
        """)
        self.suggest_button.clicked.connect(self.get_creative_ideas)
        ai_button_layout.addWidget(self.suggest_button)
        
        # 添加第一行按钮到创意布局
        creative_layout.addLayout(ai_button_layout)
        
        # 创建第二行按钮（图片相关创意）
        img_creative_layout = QHBoxLayout()
        
        # 创建基于图片的创意生成按钮
        self.image_ideas_button = QPushButton("🔍 基于图片生成创意")
        self.image_ideas_button.setStyleSheet("""
            QPushButton {
                background-color: #009688;
                color: white;
                border-radius: 4px;
                padding: 8px 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #00897B;
            }
            QPushButton:pressed {
                background-color: #00796B;
            }
            QPushButton:disabled {
                background-color: #B2DFDB;
                color: #E0E0E0;
            }
        """)
        self.image_ideas_button.clicked.connect(self.generate_image_based_ideas)
        self.image_ideas_button.setEnabled(False)  # 初始禁用，等有图片上传后启用
        img_creative_layout.addWidget(self.image_ideas_button)
        
        # 创建电商图片创意按钮
        self.ecommerce_button = QPushButton("🛒 电商图片创意")
        self.ecommerce_button.setStyleSheet("""
            QPushButton {
                background-color: #E91E63;
                color: white;
                border-radius: 4px;
                padding: 8px 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #D81B60;
            }
            QPushButton:pressed {
                background-color: #C2185B;
            }
            QPushButton:disabled {
                background-color: #F8BBD0;
                color: #E0E0E0;
            }
        """)
        self.ecommerce_button.clicked.connect(self.generate_ecommerce_ideas)
        self.ecommerce_button.setEnabled(False)  # 初始禁用，等有图片上传后启用
        img_creative_layout.addWidget(self.ecommerce_button)
        
        # 添加第二行按钮到创意布局
        creative_layout.addLayout(img_creative_layout)
        
        
        # 设置创意组布局
        creative_group.setLayout(creative_layout)
        
        # 添加创意组到提示词布局
        prompt_layout.addWidget(creative_group)
        
        # 添加提示信息
        tip_layout = QVBoxLayout()
        
        tip_label1 = QLabel("提示: 使用AI辅助功能可以帮助您优化提示词或获取创意灵感")
        tip_label1.setStyleSheet("color: #757575; font-style: italic; font-size: 12px; margin-top: 5px;")
        tip_layout.addWidget(tip_label1)
        
        tip_label2 = QLabel("提示: 使用\"添加图片文件名到提示词\"按钮可将上传图片的文件名添加到提示词中")
        tip_label2.setStyleSheet("color: #1976D2; font-style: italic; font-size: 12px;")
        tip_layout.addWidget(tip_label2)
        
        prompt_layout.addLayout(tip_layout)
        
        # 设置提示词组布局
        prompt_group.setLayout(prompt_layout)
        
        # 添加到上部布局 - 减小提示词区域的比例
        top_layout.addWidget(prompt_group, 1)
        
        # 创建右侧生成参数配置区域
        config_group = QGroupBox("生成参数")
        config_layout = QVBoxLayout()
        
        # 创建模式指示区域
        mode_container = QWidget()
        mode_container.setStyleSheet("""
            QWidget {
                background-color: rgba(33, 150, 243, 0.1);
                border-radius: 6px;
                padding: 5px;
            }
        """)
        mode_layout = QHBoxLayout(mode_container)
        mode_layout.setContentsMargins(10, 8, 10, 8)
        
        mode_icon = QLabel("🔄")
        mode_icon.setStyleSheet("font-size: 16px;")
        mode_layout.addWidget(mode_icon)
        
        self.mode_label = QLabel("当前模式: 文生图")
        self.mode_label.setStyleSheet("font-weight: bold; color: #2196F3; font-size: 14px;")
        mode_layout.addWidget(self.mode_label)
        
        mode_layout.addStretch()
        config_layout.addWidget(mode_container)
        
        # 创建参数网格布局
        params_grid = QGridLayout()
        params_grid.setContentsMargins(5, 10, 5, 10)
        params_grid.setVerticalSpacing(12)
        
        # 样式化标签
        label_style = "font-weight: bold; color: #555555;"
        
        # 创建生成数量标签和输入框
        count_label = QLabel("生成数量:")
        count_label.setStyleSheet(label_style)
        params_grid.addWidget(count_label, 0, 0)
        
        # 创建数量控制布局
        count_layout = QHBoxLayout()
        count_layout.setContentsMargins(0, 0, 0, 0)
        count_layout.setSpacing(0)
        
        # 创建减少按钮
        self.decrease_button = QPushButton("−")
        self.decrease_button.setObjectName("decrease_button")
        self.decrease_button.setFixedSize(30, 30)
        self.decrease_button.setStyleSheet("""
            QPushButton {
                background-color: #F5F5F5;
                color: #424242;
                border: 1px solid #BDBDBD;
                border-top-left-radius: 4px;
                border-bottom-left-radius: 4px;
                border-right: none;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #E0E0E0;
            }
            QPushButton:pressed {
                background-color: #BDBDBD;
            }
            QPushButton:disabled {
                background-color: #F5F5F5;
                color: #BDBDBD;
            }
        """)
        self.decrease_button.clicked.connect(self.decrease_count)
        count_layout.addWidget(self.decrease_button)
        
        # 创建数量显示标签
        self.count_label = QLabel("1")
        self.count_label.setObjectName("count_label")
        self.count_label.setFixedSize(50, 30)
        self.count_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.count_label.setStyleSheet("""
            QLabel {
                background-color: #FFFFFF;
                color: #212121;
                border: 1px solid #BDBDBD;
                border-left: none;
                border-right: none;
                font-size: 14px;
                font-weight: bold;
            }
        """)
        count_layout.addWidget(self.count_label)
        
        # 创建增加按钮
        self.increase_button = QPushButton("+")
        self.increase_button.setObjectName("increase_button")
        self.increase_button.setFixedSize(30, 30)
        self.increase_button.setStyleSheet("""
            QPushButton {
                background-color: #F5F5F5;
                color: #424242;
                border: 1px solid #BDBDBD;
                border-top-right-radius: 4px;
                border-bottom-right-radius: 4px;
                border-left: none;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #E0E0E0;
            }
            QPushButton:pressed {
                background-color: #BDBDBD;
            }
            QPushButton:disabled {
                background-color: #F5F5F5;
                color: #BDBDBD;
            }
        """)
        self.increase_button.clicked.connect(self.increase_count)
        count_layout.addWidget(self.increase_button)
        
        # 创建容器widget
        count_widget = QWidget()
        count_widget.setLayout(count_layout)
        params_grid.addWidget(count_widget, 0, 1)
        
        # 初始化数量
        self.current_count = self.config_manager.get_config('generation.default_count') or 1
        self.max_count = self.config_manager.get_config('generation.max_count') or 4
        self.update_count_display()
        
        # 创建模型标签和下拉框
        model_label = QLabel("模型:")
        model_label.setStyleSheet(label_style)
        params_grid.addWidget(model_label, 1, 0)
        
        self.model_combo = QComboBox()
        self.model_combo.addItems(["nano-banana", "gemini-2.5-flash-image-preview"])
        current_model = self.config_manager.get_config('api.image_generation.model')
        if current_model:
            self.model_combo.setCurrentText(current_model)
        self.model_combo.setFixedHeight(30)
        self.model_combo.setStyleSheet("""
            QComboBox {
                padding-left: 8px;
                font-size: 13px;
            }
        """)
        params_grid.addWidget(self.model_combo, 1, 1)
        
        # 创建图片分辨率标签和下拉框
        resolution_label = QLabel("分辨率:")
        resolution_label.setStyleSheet(label_style)
        params_grid.addWidget(resolution_label, 2, 0)
        
        self.resolution_combo = QComboBox()
        self.resolution_combo.addItems(["512x512", "768x768", "1024x1024", "1536x1536"])
        self.resolution_combo.setCurrentText("1024x1024")  # 默认1024x1024
        self.resolution_combo.setFixedHeight(30)
        self.resolution_combo.setStyleSheet("""
            QComboBox {
                padding-left: 8px;
                font-size: 13px;
            }
        """)
        params_grid.addWidget(self.resolution_combo, 2, 1)
        
        # 创建图片宽高比标签和下拉框
        aspect_label = QLabel("宽高比:")
        aspect_label.setStyleSheet(label_style)
        params_grid.addWidget(aspect_label, 3, 0)
        
        self.aspect_ratio_combo = QComboBox()
        self.aspect_ratio_combo.addItems(["1:1", "4:3", "3:4", "16:9", "9:16"])
        self.aspect_ratio_combo.setCurrentText("1:1")  # 默认1:1
        self.aspect_ratio_combo.currentIndexChanged.connect(self.update_resolution_by_aspect_ratio)
        self.aspect_ratio_combo.setFixedHeight(30)
        self.aspect_ratio_combo.setStyleSheet("""
            QComboBox {
                padding-left: 8px;
                font-size: 13px;
            }
        """)
        params_grid.addWidget(self.aspect_ratio_combo, 3, 1)
        
        config_layout.addLayout(params_grid)
        
        # 添加分隔线
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        separator.setStyleSheet("background-color: #E0E0E0; max-height: 1px;")
        config_layout.addWidget(separator)
        
        # 创建按钮布局
        buttons_layout = QVBoxLayout()
        buttons_layout.setContentsMargins(5, 10, 5, 5)
        buttons_layout.setSpacing(10)
        
        # 创建配置按钮
        self.config_button = QPushButton("⚙️ 高级配置")
        self.config_button.setFixedHeight(36)
        self.config_button.setStyleSheet("""
            QPushButton {
                background-color: #607D8B;
                color: white;
                font-weight: bold;
                border-radius: 4px;
                padding: 6px 12px;
                text-align: left;
                padding-left: 15px;
            }
            QPushButton:hover {
                background-color: #546E7A;
            }
            QPushButton:pressed {
                background-color: #455A64;
            }
        """)
        self.config_button.clicked.connect(self.open_config_dialog)
        buttons_layout.addWidget(self.config_button)
        
        # 创建主题切换按钮
        self.theme_button = QPushButton("🌓 切换主题")
        self.theme_button.setFixedHeight(36)
        self.theme_button.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                color: white;
                font-weight: bold;
                border-radius: 4px;
                padding: 6px 12px;
                text-align: left;
                padding-left: 15px;
            }
            QPushButton:hover {
                background-color: #8E24AA;
            }
            QPushButton:pressed {
                background-color: #7B1FA2;
            }
        """)
        self.theme_button.clicked.connect(self.toggle_theme)
        buttons_layout.addWidget(self.theme_button)
        
        config_layout.addLayout(buttons_layout)
        config_layout.addStretch()
        
        # 设置生成参数组布局
        config_group.setLayout(config_layout)
        
        # 添加到上部布局
        top_layout.addWidget(config_group, 1)
        
        # 添加上部布局到主布局
        main_layout.addLayout(top_layout)
        
        # 创建生成按钮和状态区域 - 使用更醒目的布局
        generate_container = QWidget()
        generate_container.setStyleSheet("""
            QWidget {
                background-color: rgba(76, 175, 80, 0.1);
                border-radius: 8px;
                margin: 0px;
            }
        """)
        generate_main_layout = QVBoxLayout(generate_container)
        generate_main_layout.setContentsMargins(20, 15, 20, 15)
        
        # 创建生成按钮 - 调整样式使其更加显眼
        self.generate_button = QPushButton("🚀 生成图像")
        self.generate_button.setMinimumHeight(56)  # 增加高度
        self.generate_button.setMinimumWidth(220)  # 设置最小宽度
        self.generate_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-size: 18px;
                font-weight: bold;
                border-radius: 8px;
                padding: 10px 20px;
                letter-spacing: 1px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)
        self.generate_button.clicked.connect(self.generate_images)
        
        # 创建生成按钮布局
        generate_layout = QHBoxLayout()
        generate_layout.addStretch(1)
        generate_layout.addWidget(self.generate_button)
        generate_layout.addStretch(1)
        generate_main_layout.addLayout(generate_layout)
        
        # 创建进度条和状态文本
        progress_layout = QVBoxLayout()
        progress_layout.setSpacing(8)
        progress_layout.setContentsMargins(10, 15, 10, 5)
        
        # 添加状态文本标签
        self.status_label = QLabel("准备就绪")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("font-size: 15px; color: #555; font-weight: bold;")
        progress_layout.addWidget(self.status_label)
        
        # 添加进度条
        progress_bar_layout = QHBoxLayout()
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setMinimumWidth(400)  # 设置最小宽度
        self.progress_bar.setFixedHeight(12)
        
        # 创建进度条动画
        self.progress_animation = QPropertyAnimation(self.progress_bar, b"value")
        self.progress_animation.setDuration(300)  # 300ms动画时间
        self.progress_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: none;
                border-radius: 6px;
                background-color: #E0E0E0;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 6px;
            }
        """)
        progress_bar_layout.addWidget(self.progress_bar)
        
        # 添加进度条布局到总进度布局
        progress_layout.addLayout(progress_bar_layout)
        
        # 添加进度布局到生成容器
        generate_main_layout.addLayout(progress_layout)
        
        # 添加生成容器到主布局
        main_layout.addWidget(generate_container)
        
        # 创建生成结果区域
        result_group = QGroupBox("生成结果")
        result_layout = QVBoxLayout()
        
        # 创建生成结果缩略图区域
        self.result_scroll_area = ThumbnailScrollArea()
        result_layout.addWidget(self.result_scroll_area)
        
        # 创建导出按钮
        export_layout = QHBoxLayout()
        self.export_button = QPushButton("导出所有图片")
        self.export_button.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                font-weight: bold;
                border-radius: 3px;
                padding: 5px 15px;
            }
            QPushButton:hover {
                background-color: #1E88E5;
            }
            QPushButton:pressed {
                background-color: #1976D2;
            }
        """)
        self.export_button.clicked.connect(self.export_images)
        self.export_button.setEnabled(False)  # 初始状态禁用
        export_layout.addStretch(1)
        export_layout.addWidget(self.export_button)
        export_layout.addStretch(1)
        
        # 添加导出按钮到结果布局
        result_layout.addLayout(export_layout)
        
        # 设置生成结果组布局
        result_group.setLayout(result_layout)
        
        # 添加生成结果组到主布局
        main_layout.addWidget(result_group)
        
        # 初始化界面状态
        self.update_mode()
        
        # 应用当前主题 - 在所有UI元素创建完成后应用主题
        self.apply_theme()
    
    def update_mode(self):
        """更新生成模式 - 根据是否有上传图片自动判断"""
        if len(self.uploaded_images) > 0:
            # 有上传图片，使用图生图模式
            self.mode_label.setText("当前模式: 图生图")
            self.mode_label.setStyleSheet("font-weight: bold; color: #9C27B0;")
        else:
            # 无上传图片，使用文生图模式
            self.mode_label.setText("当前模式: 文生图")
            self.mode_label.setStyleSheet("font-weight: bold; color: #2196F3;")
        
        # 上传按钮始终启用
        self.upload_button.setEnabled(True)
        self.upload_group.setEnabled(True)
    
    def upload_images(self):
        """上传图片"""
        # 检查已上传图片数量
        if len(self.uploaded_images) >= 6:
            QMessageBox.warning(self, "警告", "最多只能上传6张图片")
            return
        
        # 打开文件对话框
        file_paths, _ = QFileDialog.getOpenFileNames(
            self, "选择图片", "", "图片文件 (*.png *.jpg *.jpeg *.webp)"
        )
        
        if not file_paths:
            return
        
        # 检查图片数量限制
        remaining = 6 - len(self.uploaded_images)
        if len(file_paths) > remaining:
            QMessageBox.warning(self, "警告", f"只能再上传{remaining}张图片，已选择{len(file_paths)}张")
            file_paths = file_paths[:remaining]
        
        # 更新状态文本
        self.status_label.setText("正在上传图片到服务器...")
        self.status_label.setStyleSheet("font-size: 14px; color: #2196F3;")
        
        # 处理每张图片
        for i, file_path in enumerate(file_paths):
            # 验证图片
            if not is_valid_image(file_path):
                QMessageBox.warning(self, "警告", f"无效的图片文件: {os.path.basename(file_path)}")
                continue
            
            # 更新进度
            progress = int((i / len(file_paths)) * 100)
            self.progress_bar.setValue(progress)
            
            # 上传图片到服务器并获取URL
            image_url = self.storage_manager.upload_image(file_path)
            
            if not image_url:
                QMessageBox.warning(self, "警告", f"上传图片失败: {os.path.basename(file_path)}")
                continue
            
            # 创建图片信息字典，包含本地路径和服务器URL
            image_info = {
                'local_path': file_path,
                'server_url': image_url,
                'filename': os.path.basename(file_path)
            }
            
            # 添加到上传图片列表
            self.uploaded_images.append(image_info)
            
            # 创建缩略图
            thumbnail = self.upload_scroll_area.add_thumbnail(image_path=file_path)
            
            # 连接信号 - 使用functools.partial来正确捕获变量
            from functools import partial
            thumbnail.doubleClicked.connect(partial(self.preview_image, image_path=file_path))
            thumbnail.delete_requested.connect(partial(self.delete_uploaded_image, thumbnail, image_info))
        
        # 完成上传
        self.progress_bar.setValue(100)
        self.status_label.setText(f"成功上传{len([info for info in self.uploaded_images if isinstance(info, dict)])}张图片")
        self.status_label.setStyleSheet("font-size: 14px; color: #4CAF50;")
        
        # 2秒后恢复状态
        QTimer.singleShot(2000, lambda: self.status_label.setText("准备就绪"))
        QTimer.singleShot(2000, lambda: self.status_label.setStyleSheet("font-size: 14px; color: #555;"))
        QTimer.singleShot(2000, lambda: self.progress_bar.setValue(0))
        
        # 更新图片计数和模式
        self.update_image_count()
        self.update_mode()
    
    def update_image_count(self):
        """更新图片计数"""
        count = len(self.uploaded_images)
        self.image_count_label.setText(f"已上传: {count}/6")
        
        # 根据是否有上传图片来启用/禁用基于图片的创意生成按钮和电商图片创意按钮
        has_images = count > 0
        self.image_ideas_button.setEnabled(has_images)
        self.ecommerce_button.setEnabled(has_images)
    
    def delete_uploaded_image(self, thumbnail, image_info):
        """删除上传的图片
        
        Args:
            thumbnail: 缩略图小部件
            image_info: 图片信息字典或图片路径（兼容旧格式）
        """
        # 兼容处理：如果传入的是字符串路径，转换为字典格式
        if isinstance(image_info, str):
            # 查找对应的图片信息
            for info in self.uploaded_images:
                if isinstance(info, dict) and info['local_path'] == image_info:
                    image_info = info
                    break
                elif info == image_info:
                    # 旧格式，直接移除
                    self.uploaded_images.remove(image_info)
                    break
        
        # 从列表中移除
        if image_info in self.uploaded_images:
            self.uploaded_images.remove(image_info)
        
        # 移除缩略图
        self.upload_scroll_area.remove_thumbnail(thumbnail)
        
        # 更新图片计数和模式
        self.update_image_count()
        self.update_mode()
    
    def preview_image(self, image_path=None, image_data=None):
        """预览图片
        
        Args:
            image_path: 图片路径
            image_data: 图片数据 (PIL.Image)
        """
        # 创建图片查看器对话框
        viewer = ImageViewer(image_path, image_data, self)
        viewer.exec()
    
    def optimize_prompt(self):
        """AI优化提示词"""
        # 获取当前提示词
        prompt = self.prompt_edit.toPlainText().strip()
        
        if not prompt:
            QMessageBox.warning(self, "警告", "请先输入提示词")
            return
        
        # 更新状态文本
        self.status_label.setText("正在优化提示词，请稍候...")
        self.status_label.setStyleSheet("font-size: 14px; color: #2196F3;")
        
        # 禁用按钮，防止重复点击
        self.optimize_button.setEnabled(False)
        self.suggest_button.setEnabled(False)
        
        try:
            # 调用AI辅助优化提示词
            optimized = self.ai_assistant.optimize_prompt(prompt)
            
            if optimized:
                # 更新提示词输入框
                self.prompt_edit.setPlainText(optimized)
                self.status_label.setText("提示词已优化")
                self.status_label.setStyleSheet("font-size: 14px; color: #4CAF50;")
            else:
                self.status_label.setText("优化提示词失败，请检查API配置")
                self.status_label.setStyleSheet("font-size: 14px; color: #f44336;")
        except Exception as e:
            self.status_label.setText(f"优化提示词出错: {str(e)}")
            self.status_label.setStyleSheet("font-size: 14px; color: #f44336;")
        finally:
            # 恢复按钮状态
            self.optimize_button.setEnabled(True)
            self.suggest_button.setEnabled(True)
            
            # 2秒后恢复状态文本
            QTimer.singleShot(2000, lambda: self.status_label.setText("准备就绪"))
            QTimer.singleShot(2000, lambda: self.status_label.setStyleSheet("font-size: 14px; color: #555;"))
    
    def generate_image_based_ideas(self):
        """基于上传图片生成创意提示词"""
        if not self.uploaded_images:
            QMessageBox.warning(self, "警告", "请先上传图片")
            return
        
        # 禁用按钮，防止重复点击
        self.image_ideas_button.setEnabled(False)
        
        # 根据图片数量更新状态信息
        if len(self.uploaded_images) == 1:
            self.status_label.setText("正在分析图片并生成创意提示词...")
        else:
            self.status_label.setText(f"正在分析{len(self.uploaded_images)}张图片并生成组合创意提示词...")
        self.status_label.setStyleSheet("font-size: 14px; color: #2196F3;")
        
        try:
            # 从已上传的图片中提取URL
            image_urls = []
            for image_info in self.uploaded_images:
                if isinstance(image_info, dict):
                    # 新格式：字典包含server_url
                    image_urls.append(image_info['server_url'])
                else:
                    # 旧格式：直接是路径，需要上传
                    url = self.storage_manager.upload_image(image_info)
                    if url:
                        image_urls.append(url)
            
            if not image_urls:
                self.status_label.setText("没有可用的图片URL")
                self.status_label.setStyleSheet("font-size: 14px; color: #f44336;")
                self.image_ideas_button.setEnabled(True)
                return
            
            # 根据图片数量更新状态信息
            if len(image_urls) == 1:
                self.status_label.setText("正在分析图片内容...")
            else:
                self.status_label.setText(f"正在分析{len(image_urls)}张图片并生成组合创意...")
            
            # 调用AI助手生成基于图片的创意
            creative_prompt = self.ai_assistant.generate_image_based_ideas(image_urls)
            
            if creative_prompt:
                # 将生成的创意提示词填入输入框
                self.prompt_edit.setPlainText(creative_prompt)
                
                # 根据图片数量显示不同的成功信息
                if len(image_urls) == 1:
                    success_message = "已生成基于图片的创意提示词"
                else:
                    success_message = f"已生成基于{len(image_urls)}张图片组合的创意提示词"
                
                self.status_label.setText(success_message)
                self.status_label.setStyleSheet("font-size: 14px; color: #4CAF50;")
            else:
                self.status_label.setText("生成创意提示词失败，请检查API配置")
                self.status_label.setStyleSheet("font-size: 14px; color: #f44336;")
        except Exception as e:
            self.status_label.setText(f"创意生成出错: {str(e)}")
            self.status_label.setStyleSheet("font-size: 14px; color: #f44336;")
        finally:
            # 恢复按钮状态
            self.image_ideas_button.setEnabled(True)
            
            # 2秒后恢复状态文本
            QTimer.singleShot(2000, lambda: self.status_label.setText("准备就绪"))
            QTimer.singleShot(2000, lambda: self.status_label.setStyleSheet("font-size: 14px; color: #555;"))
    
    def get_creative_ideas(self):
        """获取AI创意建议"""
        # 创建创意建议对话框
        dialog = CreativeDialog(self, self.ai_assistant)
        
        # 连接信号
        dialog.prompt_generated.connect(self.apply_creative_prompt)
        
        # 显示对话框
        dialog.exec()
    
    def apply_creative_prompt(self, prompt):
        """应用生成的创意提示词
        
        Args:
            prompt: 生成的提示词
        """
        # 将生成的提示词填入输入框
        self.prompt_edit.setPlainText(prompt)
        
        # 显示成功消息
        self.status_label.setText("已应用AI创意建议")
        self.status_label.setStyleSheet("font-size: 14px; color: #4CAF50;")
        
        # 2秒后恢复状态文本
        QTimer.singleShot(2000, lambda: self.status_label.setText("准备就绪"))
        QTimer.singleShot(2000, lambda: self.status_label.setStyleSheet("font-size: 14px; color: #555;"))
    
    # 不再需要单独的use_creative_idea方法，已直接应用创意建议
    
    def generate_images(self):
        """生成图像"""
        # 获取提示词
        prompt = self.prompt_edit.toPlainText().strip()
        
        if not prompt:
            QMessageBox.warning(self, "警告", "请输入提示词")
            return
            
        # 获取生成参数
        count = self.current_count
        
        # 检查用户剩余次数
        if self.user_manager.is_logged_in():
            user = self.user_manager.get_current_user()
            credits = user.get('credits', 0)
            
            if credits <= 0:
                QMessageBox.warning(self, "警告", "您的免费使用次数已用完，请联系管理员充值")
                return
            
            # 检查剩余次数是否足够生成请求的图片数量
            if credits < count:
                reply = QMessageBox.question(
                    self, 
                    "次数不足", 
                    f"您当前剩余{credits}次，不足以生成{count}张图片。是否仅生成{credits}张图片？",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.Yes
                )
                
                if reply == QMessageBox.StandardButton.Yes:
                    # 调整生成数量为剩余次数
                    self.current_count = credits
                    self.update_count_display()
                    count = credits
                else:
                    return
        
        # 根据是否有上传图片自动判断生成模式
        if self.uploaded_images:
            mode = "图生图"
        else:
            mode = "文生图"
        
        # 获取生成参数
        model = self.model_combo.currentText()
        size = self.resolution_combo.currentText()
        
        # 更新API客户端的模型
        self.config_manager.set_config('api.image_generation.model', model)
        self.api_client.update_config()
        
        # 禁用生成按钮
        self.generate_button.setEnabled(False)
        
        # 清除之前的生成结果
        self.result_scroll_area.clear_thumbnails()
        self.generated_images = []
        
        # 禁用导出按钮
        self.export_button.setEnabled(False)
        
        # 更新状态文本
        self.status_label.setText("正在准备生成图像...")
        self.status_label.setStyleSheet("font-size: 14px; color: #2196F3;")
        
        try:
            if mode == "图生图":
                # 从已上传的图片中提取URL
                image_urls = []
                for image_info in self.uploaded_images:
                    if isinstance(image_info, dict):
                        # 新格式：字典包含server_url
                        image_urls.append(image_info['server_url'])
                    else:
                        # 旧格式：直接是路径，需要上传
                        url = self.storage_manager.upload_image(image_info)
                        if url:
                            image_urls.append(url)
                
                if not image_urls:
                    QMessageBox.warning(self, "警告", "没有可用的图片URL")
                    self.generate_button.setEnabled(True)
                    self.progress_bar.setValue(0)
                    self.status_label.setText("准备就绪")
                    self.status_label.setStyleSheet("font-size: 14px; color: #555;")
                    return
                
                # 更新状态文本
                self.status_label.setText(f"正在生成图像 ({count}张)，请稍候...")
                
                # 创建并启动生成线程
                self.generation_thread = GenerationThread(
                    'image_to_image', prompt, image_urls, count, self.api_client, size
                )
            else:
                # 更新状态文本
                self.status_label.setText(f"正在生成图像 ({count}张)，请稍候...")
                
                # 创建并启动生成线程
                self.generation_thread = GenerationThread(
                    'text_to_image', prompt, None, count, self.api_client, size
                )
            
            # 连接信号
            self.generation_thread.progress_updated.connect(self.update_progress)
            self.generation_thread.image_generated.connect(self.handle_single_image_generated)
            self.generation_thread.generation_complete.connect(self.handle_generation_complete)
            self.generation_thread.generation_error.connect(self.handle_generation_error)
            
            # 初始化成功生成的图片计数
            self.successful_image_count = 0
            
            # 启动线程
            self.generation_thread.start()
        except Exception as e:
            QMessageBox.critical(self, "错误", f"生成图像出错: {e}")
            self.generate_button.setEnabled(True)
            self.progress_bar.setValue(0)
            self.status_label.setText("生成失败")
            self.status_label.setStyleSheet("font-size: 14px; color: #f44336;")
    
    def update_progress(self, value):
        """更新进度条
        
        Args:
            value: 进度值 (0-100)
        """
        # 使用AnimationUtils更新进度条
        self.progress_animation.setStartValue(self.progress_bar.value())
        self.progress_animation.setEndValue(value)
        self.progress_animation.start()
        
        # 根据进度更新状态文本
        if value < 30:
            self.status_label.setText(f"正在生成图像...({value}%)")
        elif value < 60:
            self.status_label.setText(f"正在处理图像数据...({value}%)")
        elif value < 90:
            self.status_label.setText(f"即将完成...({value}%)")
        elif value == 100:
            self.status_label.setText("图像生成完成！")
            self.status_label.setStyleSheet("font-size: 14px; color: #4CAF50;")
    
    def handle_single_image_generated(self, base64_str):
        """处理单张图片生成完成
        
        Args:
            base64_str: Base64编码的单张图像数据
        """
        try:
            # 创建临时文件
            temp_dir = os.path.join(os.getcwd(), 'temp')
            os.makedirs(temp_dir, exist_ok=True)
            
            # 保存图像
            image_path = base64_to_image(base64_str)
            
            if image_path:
                # 加载图像
                image = Image.open(image_path)
                
                # 添加到生成的图像列表
                self.generated_images.append((image_path, image))
                
                # 创建缩略图
                thumbnail = self.result_scroll_area.add_thumbnail(image_path=image_path)
                
                # 连接信号 - 使用functools.partial来正确捕获变量
                from functools import partial
                thumbnail.doubleClicked.connect(partial(self.preview_image, image_path=image_path))
                
                # 如果用户已登录，则记录生成历史
                if self.user_manager.is_logged_in():
                    try:
                        # 上传图片到对象存储
                        image_url = self.storage_manager.upload_image(image_path)
                        
                        if image_url:
                            # 获取生成参数
                            parameters = {
                                "mode": self.mode_label.text().split(": ")[1],
                                "model": self.model_combo.currentText(),
                                "resolution": self.resolution_combo.currentText(),
                                "aspect_ratio": self.aspect_ratio_combo.currentText()
                            }
                            
                            # 获取当前用户
                            user = self.user_manager.get_current_user()
                            
                            # 记录生成历史
                            self.user_manager.add_generation_record(
                                user['id'],
                                self.prompt_edit.toPlainText(),
                                image_url,
                                parameters
                            )
                            
                            # 增加成功生成的图片计数
                            self.successful_image_count += 1
                            
                            # 实时更新用户信息显示
                            self.user_info_widget.update_display()
                    except Exception as e:
                        print(f"记录生成历史失败: {str(e)}")
                
                # 更新状态文本
                count = len(self.generated_images)
                self.status_label.setText(f"已生成 {count} 张图像，继续生成中...")
                
                # 启用导出按钮
                if count > 0:
                    self.export_button.setEnabled(True)
        except Exception as e:
            print(f"处理单张生成图像失败: {str(e)}")
    
    def handle_generation_complete(self, base64_images):
        """处理生成完成
        
        Args:
            base64_images: Base64编码的图像数据列表
        """
        if not base64_images:
            QMessageBox.warning(self, "警告", "未生成任何图像")
            self.generate_button.setEnabled(True)
            self.status_label.setText("生成失败 - 未返回图像")
            self.status_label.setStyleSheet("font-size: 14px; color: #f44336;")
            return
        
        # 所有图片已经在handle_single_image_generated中处理过了
        # 这里只需要更新最终状态
        
        # 恢复生成按钮
        self.generate_button.setEnabled(True)
        
        # 更新状态文本
        count = len(self.generated_images)
        self.status_label.setText(f"成功生成 {count} 张图像！")
        self.status_label.setStyleSheet("font-size: 14px; color: #4CAF50;")
        
        # 更新用户信息显示（更新生成图片数量）
        if self.user_manager.is_logged_in():
            # 使用已记录的成功生成图片数量
            if self.successful_image_count > 0:
                # 扣除对应数量的使用次数
                user = self.user_manager.get_current_user()
                self.user_manager.update_user_credits(user['id'], -self.successful_image_count)
                print(f"已扣除 {self.successful_image_count} 次使用次数")
            
            # 更新用户信息显示
            self.user_info_widget.update_display()
        
        # 启用导出按钮
        if count > 0:
            self.export_button.setEnabled(True)
    
    def handle_generation_error(self, error_msg):
        """处理生成错误
        
        Args:
            error_msg: 错误消息
        """
        QMessageBox.critical(self, "错误", f"生成图像出错: {error_msg}")
        self.generate_button.setEnabled(True)
        self.progress_bar.setValue(0)
        
        # 更新状态文本
        self.status_label.setText(f"生成失败: {error_msg}")
        
        # 为错误提示添加颜色过渡动画
        from PyQt6.QtGui import QColor
        start_color = QColor(244, 67, 54)  # #f44336
        end_color = QColor(200, 0, 0)      # 深红色
        AnimationUtils.color_transition(self.status_label, start_color, end_color, 1000)
    
    def update_resolution_by_aspect_ratio(self):
        """根据选择的宽高比更新分辨率选项"""
        aspect_ratio = self.aspect_ratio_combo.currentText()
        current_resolution = self.resolution_combo.currentText()
        
        # 清除当前选项
        self.resolution_combo.clear()
        
        if aspect_ratio == "1:1":
            # 正方形
            self.resolution_combo.addItems(["512x512", "768x768", "1024x1024", "1536x1536"])
        elif aspect_ratio == "4:3":
            # 横向矩形 4:3
            self.resolution_combo.addItems(["512x384", "768x576", "1024x768", "1536x1152"])
        elif aspect_ratio == "3:4":
            # 纵向矩形 3:4
            self.resolution_combo.addItems(["384x512", "576x768", "768x1024", "1152x1536"])
        elif aspect_ratio == "16:9":
            # 宽屏横向 16:9
            self.resolution_combo.addItems(["512x288", "768x432", "1024x576", "1536x864"])
        elif aspect_ratio == "9:16":
            # 宽屏纵向 9:16
            self.resolution_combo.addItems(["288x512", "432x768", "576x1024", "864x1536"])
        
        # 尝试恢复之前选择的分辨率级别
        try:
            old_size = int(current_resolution.split('x')[0])
            for i in range(self.resolution_combo.count()):
                new_size = int(self.resolution_combo.itemText(i).split('x')[0])
                if new_size >= old_size:
                    self.resolution_combo.setCurrentIndex(i)
                    break
        except:
            # 如果出错，选择第二个选项（通常是中等大小）
            if self.resolution_combo.count() > 1:
                self.resolution_combo.setCurrentIndex(1)
    
    def toggle_theme(self):
        """切换主题"""
        # 使用AnimationUtils实现淡出动画
        fade_out_anim = AnimationUtils.fade_out(self, 200)
        
        # 连接淡出完成信号到主题切换
        def switch_theme():
            # 切换主题
            if self.current_theme == 'light':
                self.current_theme = 'dark'
                self.theme_button.setIcon(QIcon("resources/light_mode.png"))
                self.theme_button.setToolTip("切换到浅色主题")
            else:
                self.current_theme = 'light'
                self.theme_button.setIcon(QIcon("resources/dark_mode.png"))
                self.theme_button.setToolTip("切换到深色主题")
                
            # 保存配置
            self.config_manager.set_config('ui.theme', self.current_theme)
            
            # 应用主题
            self.apply_theme()
            
            # 使用AnimationUtils实现淡入动画
            fade_in_anim = AnimationUtils.fade_in(self, 200)
            
            # 显示提示
            self.status_label.setText(f"已切换到{self.current_theme == 'dark' and '深色' or '浅色'}主题")
        
        # 连接淡出完成信号
        fade_out_anim.finished.connect(switch_theme)
    
    def apply_theme(self):
        """应用主题"""
        if self.current_theme == 'dark':
            # 深色主题
            self.setStyleSheet("""
                QWidget {
                    background-color: #1E1E1E;
                    color: #E0E0E0;
                }
                QMainWindow {
                    background-color: #1E1E1E;
                }
                QGroupBox {
                    border: 1px solid #424242;
                    border-radius: 6px;
                    margin-top: 12px;
                    font-weight: bold;
                    color: #FFFFFF;
                    padding-top: 5px;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 10px;
                    padding: 0 8px;
                    background-color: #1E1E1E;
                    color: #64B5F6;
                }
                QTextEdit, QLineEdit, QSpinBox, QComboBox {
                    background-color: #2D2D2D;
                    border: 1px solid #424242;
                    color: #FFFFFF;
                    border-radius: 4px;
                    padding: 4px;
                }
                /* 特别强调提示词输入框的样式 */
                QTextEdit#prompt_edit {
                    background-color: #2D2D2D !important;
                    color: #FFFFFF !important;
                    border: 1px solid #424242;
                    border-radius: 5px;
                    padding: 5px;
                    font-size: 14px;
                }
                QTextEdit:focus, QLineEdit:focus, QSpinBox:focus, QComboBox:focus {
                    border: 1px solid #64B5F6;
                }
                QPushButton {
                    background-color: #0D47A1;
                    color: white;
                    border: none;
                    border-radius: 4px;
                    padding: 6px 12px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #1565C0;
                }
                QPushButton:pressed {
                    background-color: #0D47A1;
                }
                QPushButton:disabled {
                    background-color: #263238;
                    color: #757575;
                }
                QProgressBar {
                    border: 1px solid #424242;
                    border-radius: 4px;
                    background-color: #2D2D2D;
                    height: 12px;
                    text-align: center;
                }
                QProgressBar::chunk {
                    background-color: #2196F3;
                    border-radius: 3px;
                }
                QLabel {
                    color: #E0E0E0;
                }
                QComboBox {
                    padding: 4px 8px;
                }
                QComboBox::drop-down {
                    subcontrol-origin: padding;
                    subcontrol-position: top right;
                    width: 15px;
                    border-left: 1px solid #424242;
                }
                QScrollBar:vertical {
                    border: none;
                    background: #2D2D2D;
                    width: 10px;
                    border-radius: 5px;
                }
                QScrollBar::handle:vertical {
                    background: #424242;
                    min-height: 20px;
                    border-radius: 5px;
                }
                QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                    height: 0px;
                }
                QScrollBar:horizontal {
                    border: none;
                    background: #2D2D2D;
                    height: 10px;
                    border-radius: 5px;
                }
                QScrollBar::handle:horizontal {
                    background: #424242;
                    min-width: 20px;
                    border-radius: 5px;
                }
                QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
                    width: 0px;
                }
                /* 数量控制按钮样式 */
                QPushButton#decrease_button, QPushButton#increase_button {
                    background-color: #2D2D2D;
                    color: #E0E0E0;
                    border: 1px solid #424242;
                    font-size: 16px;
                    font-weight: bold;
                }
                QPushButton#decrease_button:hover, QPushButton#increase_button:hover {
                    background-color: #424242;
                }
                QPushButton#decrease_button:pressed, QPushButton#increase_button:pressed {
                    background-color: #616161;
                }
                QPushButton#decrease_button:disabled, QPushButton#increase_button:disabled {
                    background-color: #1E1E1E;
                    color: #757575;
                }
                QLabel#count_label {
                    background-color: #2D2D2D;
                    color: #FFFFFF;
                    border: 1px solid #424242;
                    font-size: 14px;
                    font-weight: bold;
                }
            """)
            
            # 更新生成按钮样式
            self.generate_button.setStyleSheet("""
                QPushButton {
                    background-color: #388E3C;
                    color: white;
                    font-size: 16px;
                    font-weight: bold;
                    border-radius: 5px;
                }
                QPushButton:hover {
                    background-color: #2E7D32;
                }
                QPushButton:pressed {
                    background-color: #1B5E20;
                }
            """)
            
            # 更新主题按钮文本
            self.theme_button.setText("切换到浅色主题")
        else:
            # 浅色主题
            self.setStyleSheet("""
                QWidget {
                    background-color: #F5F5F5;
                    color: #212121;
                }
                QMainWindow {
                    background-color: #F5F5F5;
                }
                QGroupBox {
                    border: 1px solid #BDBDBD;
                    border-radius: 6px;
                    margin-top: 12px;
                    font-weight: bold;
                    padding-top: 5px;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 10px;
                    padding: 0 8px;
                    background-color: #F5F5F5;
                    color: #1976D2;
                }
                QTextEdit, QLineEdit, QSpinBox, QComboBox {
                    background-color: #FFFFFF;
                    border: 1px solid #BDBDBD;
                    color: #212121;
                    border-radius: 4px;
                    padding: 4px;
                }
                /* 特别设置提示词输入框的浅色主题样式 */
                QTextEdit#prompt_edit {
                    border: 1px solid #BDBDBD;
                    border-radius: 5px;
                    padding: 5px;
                    font-size: 14px;
                    background-color: #FFFFFF;
                    color: #212121;
                }
                QTextEdit:focus, QLineEdit:focus, QSpinBox:focus, QComboBox:focus {
                    border: 1px solid #2196F3;
                }
                QPushButton {
                    background-color: #2196F3;
                    color: white;
                    border: none;
                    border-radius: 4px;
                    padding: 6px 12px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #42A5F5;
                }
                QPushButton:pressed {
                    background-color: #1E88E5;
                }
                QPushButton:disabled {
                    background-color: #BBDEFB;
                    color: #FFFFFF;
                }
                QProgressBar {
                    border: 1px solid #BDBDBD;
                    border-radius: 4px;
                    background-color: #FFFFFF;
                    height: 12px;
                    text-align: center;
                }
                QProgressBar::chunk {
                    background-color: #2196F3;
                    border-radius: 3px;
                }
                QLabel {
                    color: #212121;
                }
                QComboBox {
                    padding: 4px 8px;
                }
                QComboBox::drop-down {
                    subcontrol-origin: padding;
                    subcontrol-position: top right;
                    width: 15px;
                    border-left: 1px solid #BDBDBD;
                }
                QScrollBar:vertical {
                    border: none;
                    background: #EEEEEE;
                    width: 10px;
                    border-radius: 5px;
                }
                QScrollBar::handle:vertical {
                    background: #BDBDBD;
                    min-height: 20px;
                    border-radius: 5px;
                }
                QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                    height: 0px;
                }
                QScrollBar:horizontal {
                    border: none;
                    background: #EEEEEE;
                    height: 10px;
                    border-radius: 5px;
                }
                QScrollBar::handle:horizontal {
                    background: #BDBDBD;
                    min-width: 20px;
                    border-radius: 5px;
                }
                QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
                    width: 0px;
                }
                /* 数量控制按钮样式 */
                QPushButton#decrease_button, QPushButton#increase_button {
                    background-color: #F5F5F5;
                    color: #424242;
                    border: 1px solid #BDBDBD;
                    font-size: 16px;
                    font-weight: bold;
                }
                QPushButton#decrease_button:hover, QPushButton#increase_button:hover {
                    background-color: #E0E0E0;
                }
                QPushButton#decrease_button:pressed, QPushButton#increase_button:pressed {
                    background-color: #BDBDBD;
                }
                QPushButton#decrease_button:disabled, QPushButton#increase_button:disabled {
                    background-color: #F5F5F5;
                    color: #BDBDBD;
                }
                QLabel#count_label {
                    background-color: #FFFFFF;
                    color: #212121;
                    border: 1px solid #BDBDBD;
                    font-size: 14px;
                    font-weight: bold;
                }
            """)
            
            # 恢复生成按钮样式
            self.generate_button.setStyleSheet("""
                QPushButton {
                    background-color: #4CAF50;
                    color: white;
                    font-size: 16px;
                    font-weight: bold;
                    border-radius: 5px;
                }
                QPushButton:hover {
                    background-color: #45a049;
                }
                QPushButton:pressed {
                    background-color: #3d8b40;
                }
            """)
            
            # 更新主题按钮文本
            self.theme_button.setText("切换到深色主题")
    
    def handle_dropped_images(self, image_files):
        """处理拖放到提示词输入框的图片文件
        
        Args:
            image_files: 图片文件路径列表
        """
        # 检查已上传图片数量
        remaining = 6 - len(self.uploaded_images)
        if remaining <= 0:
            QMessageBox.warning(self, "警告", "已达到最大上传图片数量(6张)")
            return
            
        # 限制上传数量
        if len(image_files) > remaining:
            QMessageBox.warning(self, "警告", f"只能再上传{remaining}张图片，已选择{len(image_files)}张")
            image_files = image_files[:remaining]

        # 更新状态文本
        self.status_label.setText("正在上传拖拽的图片到服务器...")
        self.status_label.setStyleSheet("font-size: 14px; color: #2196F3;")
        
        # 处理每张图片
        for i, file_path in enumerate(image_files):
            # 验证图片
            if not is_valid_image(file_path):
                QMessageBox.warning(self, "警告", f"无效的图片文件: {os.path.basename(file_path)}")
                continue
            
            # 更新进度
            progress = int((i / len(image_files)) * 100)
            self.progress_bar.setValue(progress)
            
            # 上传图片到服务器并获取URL
            image_url = self.storage_manager.upload_image(file_path)
            
            if not image_url:
                QMessageBox.warning(self, "警告", f"上传图片失败: {os.path.basename(file_path)}")
                continue
            
            # 创建图片信息字典，包含本地路径和服务器URL
            image_info = {
                'local_path': file_path,
                'server_url': image_url,
                'filename': os.path.basename(file_path)
            }
            
            # 添加到上传图片列表
            self.uploaded_images.append(image_info)
            
            # 创建缩略图
            thumbnail = self.upload_scroll_area.add_thumbnail(image_path=file_path)
            
            # 连接信号 - 使用functools.partial来正确捕获变量
            from functools import partial
            thumbnail.doubleClicked.connect(partial(self.preview_image, image_path=file_path))
            thumbnail.delete_requested.connect(partial(self.delete_uploaded_image, thumbnail, image_info))
        
        # 完成上传
        self.progress_bar.setValue(100)
        self.status_label.setText(f"成功上传{len([info for info in self.uploaded_images if isinstance(info, dict)])}张图片")
        self.status_label.setStyleSheet("font-size: 14px; color: #4CAF50;")
        
        # 2秒后恢复状态
        QTimer.singleShot(2000, lambda: self.status_label.setText("准备就绪"))
        QTimer.singleShot(2000, lambda: self.status_label.setStyleSheet("font-size: 14px; color: #555;"))
        QTimer.singleShot(2000, lambda: self.progress_bar.setValue(0))
        
        # 更新图片计数和模式
        self.update_image_count()
        self.update_mode()
    
    def open_config_dialog(self):
        """打开配置对话框"""
        dialog = ConfigDialog(self.config_manager, self)
        if dialog.exec():
            # 更新各组件的配置
            self.storage_manager.update_config()
            self.api_client.update_config()
            self.ai_assistant.update_config()
            
            # 更新界面
            self.count_spin.setMaximum(self.config_manager.get_config('generation.max_count') or 4)
            self.count_spin.setValue(self.config_manager.get_config('generation.default_count') or 1)
            
            current_model = self.config_manager.get_config('api.image_generation.model')
            if current_model:
                self.model_combo.setCurrentText(current_model)
                
            # 应用当前主题
            self.apply_theme()
    
    def generate_ecommerce_ideas(self):
        """生成电商图片创意"""
        if not self.uploaded_images:
            QMessageBox.warning(self, "警告", "请先上传产品图片")
            return
        
        # 创建电商图片类型选择对话框
        dialog = EcommerceImageTypeDialog(self)
        
        # 连接信号 - 选择类型后立即关闭对话框并开始生成
        dialog.type_selected.connect(self.start_ecommerce_generation)
        
        # 显示对话框（模态，选择后自动关闭）
        dialog.exec()
    
    def start_ecommerce_generation(self, ecommerce_type):
        """开始电商图片创意生成（异步）"""
        # 使用QTimer.singleShot来异步执行生成过程
        QTimer.singleShot(0, lambda: self.generate_ecommerce_image_ideas(ecommerce_type))
    
    def generate_ecommerce_image_ideas(self, ecommerce_type):
        """根据选择的电商图片类型生成创意
        
        Args:
            ecommerce_type: 电商图片类型
        """
        # 禁用按钮，防止重复点击
        self.ecommerce_button.setEnabled(False)
        
        # 更新状态信息和进度条
        self.status_label.setText(f"正在生成{ecommerce_type}类型的电商图片创意...")
        self.status_label.setStyleSheet("font-size: 14px; color: #2196F3;")
        self.progress_bar.setValue(10)
        
        try:
            # 从已上传的图片中提取URL
            image_urls = []
            for image_info in self.uploaded_images:
                if isinstance(image_info, dict):
                    # 新格式：字典包含server_url
                    image_urls.append(image_info['server_url'])
                else:
                    # 旧格式：直接是路径，需要上传
                    url = self.storage_manager.upload_image(image_info)
                    if url:
                        image_urls.append(url)
            
            if not image_urls:
                self.status_label.setText("没有可用的图片URL")
                self.status_label.setStyleSheet("font-size: 14px; color: #f44336;")
                self.progress_bar.setValue(0)
                self.ecommerce_button.setEnabled(True)
                return
            
            # 更新进度和状态信息
            self.progress_bar.setValue(30)
            self.status_label.setText(f"正在分析产品图片，生成{ecommerce_type}类型创意...")
            
            # 调用AI助手生成电商图片创意
            self.progress_bar.setValue(50)
            creative_prompt = self.ai_assistant.generate_image_based_ideas(image_urls, ecommerce_type)
            
            if creative_prompt:
                # 将生成的创意提示词填入输入框
                self.prompt_edit.setPlainText(creative_prompt)
                
                # 显示成功信息和完成进度
                self.progress_bar.setValue(100)
                success_message = f"已生成{ecommerce_type}类型的电商图片创意提示词"
                self.status_label.setText(success_message)
                self.status_label.setStyleSheet("font-size: 14px; color: #4CAF50;")
            else:
                self.progress_bar.setValue(0)
                self.status_label.setText("生成电商图片创意失败，请检查API配置")
                self.status_label.setStyleSheet("font-size: 14px; color: #f44336;")
        except Exception as e:
            self.progress_bar.setValue(0)
            self.status_label.setText(f"生成电商图片创意出错: {str(e)}")
            self.status_label.setStyleSheet("font-size: 14px; color: #f44336;")
        finally:
            # 恢复按钮状态
            self.ecommerce_button.setEnabled(True)
            
            # 2秒后恢复状态文本和进度条
            QTimer.singleShot(2000, lambda: self.status_label.setText("准备就绪"))
            QTimer.singleShot(2000, lambda: self.status_label.setStyleSheet("font-size: 14px; color: #555;"))
            QTimer.singleShot(2000, lambda: self.progress_bar.setValue(0))
    
    
    def export_images(self):
        """导出所有生成的图片"""
        if not self.generated_images:
            QMessageBox.warning(self, "警告", "没有可导出的图片")
            return
            
        # 选择导出目录
        export_dir = QFileDialog.getExistingDirectory(
            self, "选择导出目录", os.path.expanduser("~")
        )
        
        if not export_dir:
            return  # 用户取消选择
            
        try:
            # 更新状态
            self.status_label.setText("正在导出图片...")
            self.status_label.setStyleSheet("font-size: 14px; color: #2196F3;")
            
            # 导出计数
            success_count = 0
            
            # 导出所有图片
            for i, (image_path, _) in enumerate(self.generated_images):
                if image_path and os.path.exists(image_path):
                    # 创建目标文件名
                    timestamp = int(time.time())
                    target_path = os.path.join(export_dir, f"ai_image_{timestamp}_{i}.png")
                    
                    # 复制文件
                    import shutil
                    shutil.copy2(image_path, target_path)
                    success_count += 1
            
            # 显示成功消息
            if success_count > 0:
                self.status_label.setText(f"已成功导出 {success_count} 张图片到 {export_dir}")
                self.status_label.setStyleSheet("font-size: 14px; color: #4CAF50;")
                QMessageBox.information(self, "导出成功", f"已成功导出 {success_count} 张图片到:\n{export_dir}")
            else:
                self.status_label.setText("导出失败，未能导出任何图片")
                self.status_label.setStyleSheet("font-size: 14px; color: #f44336;")
                QMessageBox.warning(self, "导出失败", "未能导出任何图片")
                
        except Exception as e:
            self.status_label.setText(f"导出失败: {str(e)}")
            self.status_label.setStyleSheet("font-size: 14px; color: #f44336;")
            QMessageBox.critical(self, "导出错误", f"导出图片时出错: {str(e)}")
    
    def clean_temp_files(self):
        """清理临时文件"""
        # 使用默认的24小时
        max_age_hours = 24
        try:
            # 尝试从配置中获取，如果没有则使用默认值
            config_value = self.config_manager.get_config('system.temp_file_max_age')
            if config_value is not None:
                max_age_hours = config_value
        except:
            pass
            
        files_removed, total_size = clean_temp_files(max_age_hours=max_age_hours)
        if files_removed > 0:
            self.status_label.setText(f"已清理 {files_removed} 个临时文件，共 {total_size/1024/1024:.2f} MB")
            self.status_label.setStyleSheet("font-size: 14px; color: #4CAF50;")
            # 2秒后恢复状态
            QTimer.singleShot(2000, lambda: self.status_label.setText("准备就绪"))
            QTimer.singleShot(2000, lambda: self.status_label.setStyleSheet("font-size: 14px; color: #555;"))
    
    def show_login_dialog(self):
        """显示登录对话框"""
        # 如果已经登录，则不显示登录对话框
        if self.user_manager.is_logged_in():
            return
        
        # 创建登录对话框，设置为独立窗口
        dialog = LoginDialog(None)  # 传入None作为父窗口，使其成为独立窗口
        dialog.login_success.connect(self.on_login_success)
        
        # 设置窗口标志，使其成为独立的窗口
        dialog.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.WindowStaysOnTopHint)
        
        # 显示对话框
        dialog.exec()  # 使用exec()确保对话框阻塞，直到用户处理完成
    
    def on_login_success(self, user):
        """登录成功处理
        
        Args:
            user: 用户信息
        """
        # 更新用户信息显示
        self.user_info_widget.update_display()
        
        # 显示欢迎消息
        nickname = user.get('nickname') or user.get('username')
        self.status_label.setText(f"欢迎，{nickname}！")
        self.status_label.setStyleSheet("font-size: 14px; color: #4CAF50;")
        
        # 2秒后恢复状态
        QTimer.singleShot(2000, lambda: self.status_label.setText("准备就绪"))
        QTimer.singleShot(2000, lambda: self.status_label.setStyleSheet("font-size: 14px; color: #555;"))
    
    def logout_user(self):
        """退出登录"""
        # 确认是否退出
        reply = QMessageBox.question(
            self, "退出登录", "确定要退出登录吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # 退出登录
            self.user_manager.logout()
            
            # 更新用户信息显示
            self.user_info_widget.update_display()
            
            # 显示消息
            self.status_label.setText("已退出登录")
            self.status_label.setStyleSheet("font-size: 14px; color: #2196F3;")
            
            # 2秒后恢复状态
            QTimer.singleShot(2000, lambda: self.status_label.setText("准备就绪"))
            QTimer.singleShot(2000, lambda: self.status_label.setStyleSheet("font-size: 14px; color: #555;"))
            
            # 显示登录对话框
            QTimer.singleShot(500, self.show_login_dialog)
    
    def show_profile_dialog(self):
        """显示个人资料对话框"""
        # 检查是否已登录
        if not self.user_manager.is_logged_in():
            self.show_login_dialog()
            return
        
        # 创建个人资料对话框，设置为独立窗口
        dialog = ProfileDialog(None)  # 传入None作为父窗口，使其成为独立窗口
        dialog.profile_updated.connect(self.on_profile_updated)
        
        # 设置窗口标志，使其成为独立的窗口
        dialog.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.WindowStaysOnTopHint)
        
        # 显示对话框
        dialog.exec()  # 使用exec()确保对话框阻塞，直到用户处理完成
    
    def on_profile_updated(self, user):
        """个人资料更新处理
        
        Args:
            user: 用户信息
        """
        # 更新用户信息显示
        self.user_info_widget.update_display()
        
        # 显示消息
        self.status_label.setText("个人资料已更新")
        self.status_label.setStyleSheet("font-size: 14px; color: #4CAF50;")
        
        # 2秒后恢复状态
        QTimer.singleShot(2000, lambda: self.status_label.setText("准备就绪"))
        QTimer.singleShot(2000, lambda: self.status_label.setStyleSheet("font-size: 14px; color: #555;"))
    
    def increase_count(self):
        """增加生成数量"""
        if self.current_count < self.max_count:
            self.current_count += 1
            self.update_count_display()
    
    def decrease_count(self):
        """减少生成数量"""
        if self.current_count > 1:
            self.current_count -= 1
            self.update_count_display()
    
    def update_count_display(self):
        """更新数量显示"""
        self.count_label.setText(str(self.current_count))
        
        # 更新按钮状态
        self.decrease_button.setEnabled(self.current_count > 1)
        self.increase_button.setEnabled(self.current_count < self.max_count)
