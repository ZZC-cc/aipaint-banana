from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox,
    QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon, QPixmap, QFont
from ..core.user_manager import UserManager
from ..utils.config_utils import ConfigManager

class LoginDialog(QDialog):
    """登录对话框"""
    
    # 登录成功信号
    login_success = pyqtSignal(dict)
    
    def showEvent(self, event):
        """显示事件处理"""
        super().showEvent(event)
        
        # 在显示时居中到父窗口
        if self.parent():
            parent_geometry = self.parent().geometry()
            x = parent_geometry.x() + (parent_geometry.width() - self.width()) // 2
            y = parent_geometry.y() + (parent_geometry.height() - self.height()) // 2
            self.move(x, y)
    
    def __init__(self, parent=None):
        """初始化登录对话框
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        
        # 设置窗口属性
        self.setWindowTitle("登录")
        self.setFixedSize(400, 350)
        self.setWindowFlags(Qt.WindowType.WindowCloseButtonHint | Qt.WindowType.MSWindowsFixedSizeDialogHint)
        
        # 设置为弹出式对话框
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)  # 关闭时自动删除
        
        # 确保对话框始终在父窗口中心
        if parent:
            self.setModal(True)
        
        # 设置窗口图标
        try:
            self.setWindowIcon(QIcon("resources/icon.png"))
        except:
            pass
        
        # 初始化用户管理器
        self.user_manager = UserManager.get_instance()
        
        # 获取当前主题
        self.config_manager = ConfigManager()
        self.current_theme = self.config_manager.get_config('ui.theme') or 'light'
        
        # 创建界面
        self.init_ui()
    
    def init_ui(self):
        """初始化界面"""
        # 创建主布局
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(20)
        
        # 根据当前主题应用样式
        if self.current_theme == 'dark':
            self.setStyleSheet("""
                QDialog {
                    background-color: #1E1E1E;
                    color: #E0E0E0;
                }
                QLabel {
                    color: #E0E0E0;
                }
                QLineEdit {
                    background-color: #2D2D2D;
                    color: #FFFFFF;
                    border: 1px solid #424242;
                    border-radius: 4px;
                    padding: 5px 10px;
                }
                QLineEdit:focus {
                    border: 1px solid #64B5F6;
                }
            """)
        else:
            self.setStyleSheet("""
                QDialog {
                    background-color: #F5F5F5;
                    color: #212121;
                }
                QLabel {
                    color: #212121;
                }
                QLineEdit {
                    background-color: #FFFFFF;
                    color: #212121;
                    border: 1px solid #BDBDBD;
                    border-radius: 4px;
                    padding: 5px 10px;
                }
                QLineEdit:focus {
                    border: 1px solid #2196F3;
                }
            """)
        
        # 创建标题布局
        title_layout = QHBoxLayout()
        
        # 创建Logo标签
        try:
            logo_pixmap = QPixmap("resources/icon.png").scaled(64, 64, Qt.AspectRatioMode.KeepAspectRatio)
            logo_label = QLabel()
            logo_label.setPixmap(logo_pixmap)
            title_layout.addWidget(logo_label)
        except:
            pass
        
        # 创建标题标签
        # 从配置文件获取项目名称
        from ..utils.config_utils import ConfigManager
        config_manager = ConfigManager()
        config = config_manager.get_config()
        project_name = config.get('project', {}).get('name', 'AIPaint Banana')
        title_label = QLabel(project_name)
        title_label.setFont(QFont("", 18, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #2196F3;")
        title_layout.addWidget(title_label, 1)
        
        # 添加标题布局到主布局
        main_layout.addLayout(title_layout)
        
        # 创建分隔线
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        separator.setStyleSheet("background-color: #E0E0E0; max-height: 1px;")
        main_layout.addWidget(separator)
        
        # 创建表单布局
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form_layout.setVerticalSpacing(15)
        
        # 创建用户名输入框
        self.username_edit = QLineEdit()
        self.username_edit.setPlaceholderText("请输入用户名")
        self.username_edit.setFixedHeight(36)
        self.username_edit.setStyleSheet("""
            QLineEdit {
                padding: 5px 10px;
                border: 1px solid #BDBDBD;
                border-radius: 4px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 1px solid #2196F3;
            }
        """)
        form_layout.addRow("用户名:", self.username_edit)
        
        # 创建密码输入框
        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText("请输入密码")
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setFixedHeight(36)
        self.password_edit.setStyleSheet("""
            QLineEdit {
                padding: 5px 10px;
                border: 1px solid #BDBDBD;
                border-radius: 4px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 1px solid #2196F3;
            }
        """)
        form_layout.addRow("密码:", self.password_edit)
        
        # 添加表单布局到主布局
        main_layout.addLayout(form_layout)
        
        # 创建提示标签
        tip_label = QLabel("提示: 如需登录请联系管理员开通账号")
        tip_label.setStyleSheet("color: #757575; font-style: italic; font-size: 12px;")
        main_layout.addWidget(tip_label)
        
        # 添加伸缩项
        main_layout.addStretch()
        
        # 创建按钮布局
        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(0, 10, 0, 0)
        button_layout.setSpacing(10)
        
        # 添加伸缩项
        button_layout.addStretch()
        
        # 创建取消按钮
        cancel_button = QPushButton("取消")
        cancel_button.setFixedSize(100, 36)
        cancel_button.setStyleSheet("""
            QPushButton {
                background-color: #F5F5F5;
                color: #424242;
                border: 1px solid #BDBDBD;
                border-radius: 4px;
                font-weight: bold;
                font-size: 14px;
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
        
        # 创建登录按钮
        login_button = QPushButton("登录")
        login_button.setFixedSize(100, 36)
        login_button.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border-radius: 4px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #1E88E5;
            }
            QPushButton:pressed {
                background-color: #1976D2;
            }
        """)
        login_button.clicked.connect(self.login)
        button_layout.addWidget(login_button)
        
        # 添加按钮布局到主布局
        main_layout.addLayout(button_layout)
        
        # 设置布局
        self.setLayout(main_layout)
        
        # 设置回车键触发登录
        self.username_edit.returnPressed.connect(self.login)
        self.password_edit.returnPressed.connect(self.login)
    
    def login(self):
        """登录"""
        username = self.username_edit.text().strip()
        password = self.password_edit.text().strip()
        
        # 检查输入
        if not username:
            QMessageBox.warning(self, "警告", "请输入用户名")
            self.username_edit.setFocus()
            return
        
        if not password:
            QMessageBox.warning(self, "警告", "请输入密码")
            self.password_edit.setFocus()
            return
        
        # 登录
        user = self.user_manager.login(username, password)
        
        if user:
            # 登录成功
            self.login_success.emit(user)
            self.accept()
        else:
            # 登录失败
            QMessageBox.warning(self, "登录失败", "用户名或密码错误")
            self.password_edit.clear()
            self.password_edit.setFocus()
