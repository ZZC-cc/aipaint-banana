from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QLineEdit, QComboBox, QPushButton,
    QTabWidget, QWidget, QSpinBox, QMessageBox,
    QGroupBox, QFrame, QScrollArea
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon, QFont
from ..utils.config_utils import ConfigManager

class ConfigDialog(QDialog):
    """配置对话框，用于设置API密钥、模型等配置"""
    
    def __init__(self, config_manager=None, parent=None):
        """初始化配置对话框
        
        Args:
            config_manager: 配置管理器实例
            parent: 父窗口
        """
        super().__init__(parent)
        
        # 设置窗口属性
        self.setWindowTitle("高级配置")
        self.setMinimumSize(600, 500)
        
        # 设置窗口图标
        try:
            import os
            p = "resources/icon.png"
            if os.path.exists(p):
                self.setWindowIcon(QIcon(p))
        except:
            pass
        
        # 初始化配置管理器
        if config_manager is None:
            self.config_manager = ConfigManager()
        else:
            self.config_manager = config_manager
        
        # 加载配置
        self.config = self.config_manager.get_config()
        
        # 创建界面
        self.init_ui()
    
    def init_ui(self):
        """初始化界面"""
        # 创建主布局
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(10)
        
        # 创建标题标签
        title_label = QLabel("高级配置")
        title_label.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #2196F3;
            margin-bottom: 10px;
        """)
        main_layout.addWidget(title_label)
        
        # 创建描述标签
        desc_label = QLabel("在这里可以配置API密钥、存储设置、生成参数和界面选项。")
        desc_label.setStyleSheet("""
            font-size: 12px;
            color: #757575;
            margin-bottom: 15px;
        """)
        main_layout.addWidget(desc_label)
        
        # 创建分隔线
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        separator.setStyleSheet("background-color: #E0E0E0; max-height: 1px; margin-bottom: 10px;")
        main_layout.addWidget(separator)
        
        # 创建标签页控件
        tab_widget = QTabWidget()
        tab_widget.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #BDBDBD;
                border-radius: 5px;
                background-color: #FFFFFF;
            }
            QTabBar::tab {
                background-color: #F5F5F5;
                border: 1px solid #BDBDBD;
                border-bottom: none;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                padding: 8px 15px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #FFFFFF;
                border-bottom: 1px solid #FFFFFF;
            }
            QTabBar::tab:hover:!selected {
                background-color: #E0E0E0;
            }
        """)
        
        # 创建API配置标签页
        api_tab = self.create_api_tab()
        tab_widget.addTab(api_tab, "🔑 API配置")
        
        # 创建存储配置标签页
        storage_tab = self.create_storage_tab()
        tab_widget.addTab(storage_tab, "💾 存储配置")
        
        # 创建生成配置标签页
        generation_tab = self.create_generation_tab()
        tab_widget.addTab(generation_tab, "⚙️ 生成配置")
        
        # 创建UI配置标签页
        ui_tab = self.create_ui_tab()
        tab_widget.addTab(ui_tab, "🎨 界面配置")
        
        # 创建系统配置标签页
        system_tab = self.create_system_tab()
        tab_widget.addTab(system_tab, "🔧 系统配置")
        
        # 添加标签页控件到主布局
        main_layout.addWidget(tab_widget)
        
        # 创建按钮布局
        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(0, 10, 0, 0)
        button_layout.setSpacing(10)
        
        # 添加伸缩项
        button_layout.addStretch()
        
        # 创建取消按钮
        cancel_button = QPushButton("取消")
        cancel_button.setMinimumWidth(100)
        cancel_button.setMinimumHeight(36)
        cancel_button.setStyleSheet("""
            QPushButton {
                background-color: #F5F5F5;
                color: #424242;
                border: 1px solid #BDBDBD;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #E0E0E0;
            }
            QPushButton:pressed {
                background-color: #BDBDBD;
            }
        """)
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)
        
        # 创建保存按钮
        save_button = QPushButton("保存配置")
        save_button.setMinimumWidth(120)
        save_button.setMinimumHeight(36)
        save_button.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1E88E5;
            }
            QPushButton:pressed {
                background-color: #1976D2;
            }
        """)
        save_button.clicked.connect(self.save_config)
        button_layout.addWidget(save_button)
        
        # 添加按钮布局到主布局
        main_layout.addLayout(button_layout)
        
        # 设置布局
        self.setLayout(main_layout)
    
    def create_api_tab(self):
        """创建API配置标签页
        
        Returns:
            QWidget: 标签页小部件
        """
        # 创建标签页小部件
        tab = QWidget()
        
        # 创建布局
        layout = QVBoxLayout()
        
        # 创建图像生成API表单
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        
        # 创建API密钥输入框
        self.image_api_key_edit = QLineEdit()
        self.image_api_key_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.image_api_key_edit.setText(self.config.get('api', {}).get('image_generation', {}).get('api_key', ''))
        form_layout.addRow("图像生成API密钥:", self.image_api_key_edit)
        
        # 创建API基础URL输入框
        self.image_base_url_edit = QLineEdit()
        self.image_base_url_edit.setText(self.config.get('api', {}).get('image_generation', {}).get('base_url', 'https://api.gpt.ge'))
        form_layout.addRow("图像生成API基础URL:", self.image_base_url_edit)
        
        # 创建模型选择下拉框
        self.image_model_combo = QComboBox()
        self.image_model_combo.addItems(["nano-banana", "gemini-2.5-flash-image-preview"])
        current_model = self.config.get('api', {}).get('image_generation', {}).get('model', 'gemini-2.5-flash-image-preview')
        self.image_model_combo.setCurrentText(current_model)
        form_layout.addRow("图像生成模型:", self.image_model_combo)
        
        # 添加表单布局到标签页布局
        layout.addLayout(form_layout)
        
        # 添加分隔线
        layout.addWidget(QLabel(""))
        layout.addWidget(QLabel("文本AI配置 (用于提示词优化和创意建议)"))
        
        # 创建文本AI表单
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        
        # 创建API密钥输入框
        self.text_api_key_edit = QLineEdit()
        self.text_api_key_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.text_api_key_edit.setText(self.config.get('api', {}).get('text_ai', {}).get('api_key', ''))
        form_layout.addRow("文本AI API密钥:", self.text_api_key_edit)
        
        # 创建API基础URL输入框
        self.text_base_url_edit = QLineEdit()
        self.text_base_url_edit.setText(self.config.get('api', {}).get('text_ai', {}).get('base_url', 'https://ark.cn-beijing.volces.com/api/v3'))
        form_layout.addRow("文本AI API基础URL:", self.text_base_url_edit)
        
        # 创建模型选择下拉框
        self.text_model_combo = QComboBox()
        self.text_model_combo.addItems(["deepseek-v3-250324", "doubao-1-5-thinking-vision-pro-250428"])
        current_model = self.config.get('api', {}).get('text_ai', {}).get('model', 'deepseek-v3-250324')
        self.text_model_combo.setCurrentText(current_model)
        form_layout.addRow("文本AI模型:", self.text_model_combo)
        
        # 添加表单布局到标签页布局
        layout.addLayout(form_layout)
        
        # 设置标签页布局
        tab.setLayout(layout)
        
        return tab
    
    def create_storage_tab(self):
        """创建存储配置标签页
        
        Returns:
            QWidget: 标签页小部件
        """
        # 创建标签页小部件
        tab = QWidget()
        
        # 创建布局
        layout = QVBoxLayout()
        
        # 创建TOS表单
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        
        # 创建访问密钥ID输入框
        self.access_key_edit = QLineEdit()
        self.access_key_edit.setText(self.config.get('storage', {}).get('tos', {}).get('access_key', ''))
        form_layout.addRow("访问密钥ID:", self.access_key_edit)
        
        # 创建访问密钥Secret输入框
        self.secret_key_edit = QLineEdit()
        self.secret_key_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.secret_key_edit.setText(self.config.get('storage', {}).get('tos', {}).get('secret_key', ''))
        form_layout.addRow("访问密钥Secret:", self.secret_key_edit)
        
        # 创建端点输入框
        self.endpoint_edit = QLineEdit()
        self.endpoint_edit.setText(self.config.get('storage', {}).get('tos', {}).get('endpoint', 'tos-cn-beijing.volces.com'))
        form_layout.addRow("端点:", self.endpoint_edit)
        
        # 创建区域输入框
        self.region_edit = QLineEdit()
        self.region_edit.setText(self.config.get('storage', {}).get('tos', {}).get('region', 'cn-beijing'))
        form_layout.addRow("区域:", self.region_edit)
        
        # 创建存储桶名称输入框
        self.bucket_name_edit = QLineEdit()
        self.bucket_name_edit.setText(self.config.get('storage', {}).get('tos', {}).get('bucket_name', ''))
        form_layout.addRow("存储桶名称:", self.bucket_name_edit)
        
        # 添加表单布局到标签页布局
        layout.addLayout(form_layout)
        
        # 设置标签页布局
        tab.setLayout(layout)
        
        return tab
    
    def create_generation_tab(self):
        """创建生成配置标签页
        
        Returns:
            QWidget: 标签页小部件
        """
        # 创建标签页小部件
        tab = QWidget()
        
        # 创建布局
        layout = QVBoxLayout()
        
        # 创建表单
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        
        # 创建默认生成数量输入框
        self.default_count_spin = QSpinBox()
        self.default_count_spin.setMinimum(1)
        self.default_count_spin.setMaximum(10)
        self.default_count_spin.setValue(self.config.get('generation', {}).get('default_count', 1))
        form_layout.addRow("默认生成数量:", self.default_count_spin)
        
        # 创建最大生成数量输入框
        self.max_count_spin = QSpinBox()
        self.max_count_spin.setMinimum(1)
        self.max_count_spin.setMaximum(10)
        self.max_count_spin.setValue(self.config.get('generation', {}).get('max_count', 4))
        form_layout.addRow("最大生成数量:", self.max_count_spin)
        
        # 添加表单布局到标签页布局
        layout.addLayout(form_layout)
        
        # 设置标签页布局
        tab.setLayout(layout)
        
        return tab
    
    def create_ui_tab(self):
        """创建UI配置标签页
        
        Returns:
            QWidget: 标签页小部件
        """
        # 创建标签页小部件
        tab = QWidget()
        
        # 创建布局
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 创建外观组
        appearance_group = QGroupBox("外观设置")
        appearance_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #BDBDBD;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        appearance_layout = QFormLayout()
        appearance_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        appearance_layout.setVerticalSpacing(12)
        
        # 创建主题选择下拉框
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["light", "dark"])
        self.theme_combo.setItemText(0, "浅色主题")
        self.theme_combo.setItemText(1, "深色主题")
        current_theme = self.config.get('ui', {}).get('theme', 'light')
        self.theme_combo.setCurrentText("浅色主题" if current_theme == "light" else "深色主题")
        self.theme_combo.setFixedHeight(30)
        self.theme_combo.setStyleSheet("""
            QComboBox {
                padding: 5px;
                border: 1px solid #BDBDBD;
                border-radius: 4px;
            }
        """)
        appearance_layout.addRow("主题:", self.theme_combo)
        
        # 创建语言选择下拉框
        self.language_combo = QComboBox()
        self.language_combo.addItems(["简体中文", "English"])
        current_language = self.config.get('ui', {}).get('language', 'zh_CN')
        self.language_combo.setCurrentText("简体中文" if current_language == "zh_CN" else "English")
        self.language_combo.setFixedHeight(30)
        self.language_combo.setStyleSheet("""
            QComboBox {
                padding: 5px;
                border: 1px solid #BDBDBD;
                border-radius: 4px;
            }
        """)
        appearance_layout.addRow("语言:", self.language_combo)
        
        appearance_group.setLayout(appearance_layout)
        layout.addWidget(appearance_group)
        
        # 创建提示信息
        tip_label = QLabel("注意: 主题和语言设置将在重启应用后生效")
        tip_label.setStyleSheet("color: #757575; font-style: italic; font-size: 12px;")
        layout.addWidget(tip_label)
        
        # 添加伸缩项
        layout.addStretch()
        
        # 设置标签页布局
        tab.setLayout(layout)
        
        return tab
        
    def create_system_tab(self):
        """创建系统配置标签页
        
        Returns:
            QWidget: 标签页小部件
        """
        # 创建标签页小部件
        tab = QWidget()
        
        # 创建布局
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 创建临时文件清理组
        temp_group = QGroupBox("临时文件清理")
        temp_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #BDBDBD;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        temp_layout = QFormLayout()
        temp_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        temp_layout.setVerticalSpacing(12)
        
        # 创建临时文件最大保留时间输入框
        self.temp_file_max_age_spin = QSpinBox()
        self.temp_file_max_age_spin.setMinimum(1)
        self.temp_file_max_age_spin.setMaximum(168)  # 最多7天
        self.temp_file_max_age_spin.setValue(self.config.get('system', {}).get('temp_file_max_age', 24))
        self.temp_file_max_age_spin.setFixedHeight(30)
        self.temp_file_max_age_spin.setStyleSheet("""
            QSpinBox {
                padding: 5px;
                border: 1px solid #BDBDBD;
                border-radius: 4px;
            }
        """)
        temp_layout.addRow("临时文件最大保留时间 (小时):", self.temp_file_max_age_spin)
        
        # 创建临时文件清理说明
        temp_desc = QLabel("应用会定期自动清理临时文件，以节省磁盘空间。临时文件包括上传和生成的图片缓存。")
        temp_desc.setWordWrap(True)
        temp_desc.setStyleSheet("color: #757575; font-size: 12px;")
        temp_layout.addRow("", temp_desc)
        
        temp_group.setLayout(temp_layout)
        layout.addWidget(temp_group)
        
        # 添加伸缩项
        layout.addStretch()
        
        # 设置标签页布局
        tab.setLayout(layout)
        
        return tab
    
    def save_config(self):
        """保存配置"""
        try:
            # 更新图像生成API配置
            self.config_manager.set_config('api.image_generation.api_key', self.image_api_key_edit.text())
            self.config_manager.set_config('api.image_generation.base_url', self.image_base_url_edit.text())
            self.config_manager.set_config('api.image_generation.model', self.image_model_combo.currentText())
            
            # 更新文本AI配置
            self.config_manager.set_config('api.text_ai.api_key', self.text_api_key_edit.text())
            self.config_manager.set_config('api.text_ai.base_url', self.text_base_url_edit.text())
            self.config_manager.set_config('api.text_ai.model', self.text_model_combo.currentText())
            
            # 更新存储配置
            self.config_manager.set_config('storage.tos.access_key', self.access_key_edit.text())
            self.config_manager.set_config('storage.tos.secret_key', self.secret_key_edit.text())
            self.config_manager.set_config('storage.tos.endpoint', self.endpoint_edit.text())
            self.config_manager.set_config('storage.tos.region', self.region_edit.text())
            self.config_manager.set_config('storage.tos.bucket_name', self.bucket_name_edit.text())
            
            # 更新生成配置
            self.config_manager.set_config('generation.default_count', self.default_count_spin.value())
            self.config_manager.set_config('generation.max_count', self.max_count_spin.value())
            
            # 更新UI配置
            theme_value = "light" if self.theme_combo.currentText() == "浅色主题" else "dark"
            language_value = "zh_CN" if self.language_combo.currentText() == "简体中文" else "en_US"
            self.config_manager.set_config('ui.theme', theme_value)
            self.config_manager.set_config('ui.language', language_value)
            
            # 更新系统配置
            self.config_manager.set_config('system.temp_file_max_age', self.temp_file_max_age_spin.value())
            
            # 保存配置
            self.config_manager.save_config()
            
            # 显示成功消息
            QMessageBox.information(self, "成功", "配置已保存")
            
            # 接受对话框
            self.accept()
        except Exception as e:
            # 显示错误消息
            QMessageBox.critical(self, "错误", f"保存配置失败: {e}")
