from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox,
    QFrame, QCheckBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon, QPixmap, QFont
from ..core.user_manager import UserManager
from ..utils.config_utils import ConfigManager
import json
import os
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import secrets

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
        self.setFixedSize(500, 650)
        self.setWindowFlags(Qt.WindowType.WindowCloseButtonHint | Qt.WindowType.MSWindowsFixedSizeDialogHint)
        
        # 设置为弹出式对话框
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)  # 关闭时自动删除
        
        # 确保对话框始终在父窗口中心
        if parent:
            self.setModal(True)
        
        # 设置窗口图标
        try:
            import os
            p = "resources/icon.png"
            if os.path.exists(p):
                self.setWindowIcon(QIcon(p))
        except:
            pass
        
        # 初始化用户管理器
        self.user_manager = UserManager.get_instance()
        
        # 获取当前主题
        self.config_manager = ConfigManager()
        self.current_theme = self.config_manager.get_config('ui.theme') or 'light'
        
        # 创建界面
        self.init_ui()
        
        # 加载记住的密码
        self.load_remembered_password()
    
    def init_ui(self):
        """初始化界面"""
        # 创建主布局
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(20)
        
        # 根据当前主题应用样式
        if self.current_theme == 'dark':
            self.setStyleSheet("""
                QDialog {
                    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                                              stop: 0 #1E1E1E, stop: 0.5 #2D2D2D, stop: 1 #1E1E1E);
                    color: #E0E0E0;
                    border-radius: 12px;
                    border: 1px solid #424242;
                }
                QLabel {
                    color: #E0E0E0;
                    font-family: "Microsoft YaHei", "Segoe UI";
                }
                QLineEdit {
                    background-color: #2D2D2D;
                    color: #FFFFFF;
                    border: 2px solid #424242;
                    border-radius: 8px;
                    padding: 12px 15px;
                    font-size: 14px;
                    font-family: "Microsoft YaHei", "Segoe UI";
                    selection-background-color: #2196F3;
                }
                QLineEdit:focus {
                    border: 2px solid #64B5F6;
                    background-color: #333333;
                }
                QLineEdit::placeholder {
                    color: #888888;
                    font-style: italic;
                }
            """)
        else:
            self.setStyleSheet("""
                QDialog {
                    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                                              stop: 0 #F8F9FA, stop: 0.5 #FFFFFF, stop: 1 #F8F9FA);
                    color: #212121;
                    border-radius: 12px;
                    border: 1px solid #E0E0E0;
                }
                QLabel {
                    color: #212121;
                    font-family: "Microsoft YaHei", "Segoe UI";
                }
                QLineEdit {
                    background-color: #FFFFFF;
                    color: #212121;
                    border: 2px solid #E0E0E0;
                    border-radius: 8px;
                    padding: 12px 15px;
                    font-size: 14px;
                    font-family: "Microsoft YaHei", "Segoe UI";
                    selection-background-color: #2196F3;
                }
                QLineEdit:focus {
                    border: 2px solid #2196F3;
                    background-color: #F8F9FA;
                }
                QLineEdit::placeholder {
                    color: #9E9E9E;
                    font-style: italic;
                }
            """)
        
        # 创建标题容器
        title_container = QFrame()
        title_container.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                                          stop: 0 #2196F3, stop: 1 #21CBF3);
                border-radius: 10px;
                padding: 15px;
            }
        """)
        title_layout = QHBoxLayout(title_container)
        title_layout.setContentsMargins(10, 5, 10, 5)
        
        # 创建Logo标签
        try:
            logo_pixmap = QPixmap("resources/icon.png").scaled(48, 48, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            logo_label = QLabel()
            logo_label.setPixmap(logo_pixmap)
            logo_label.setStyleSheet("background: transparent;")
            title_layout.addWidget(logo_label)
        except:
            pass
        
        # 创建标题标签
        from ..utils.config_utils import ConfigManager
        config_manager = ConfigManager()
        config = config_manager.get_config()
        project_name = config.get('project', {}).get('name', 'AIPaint Banana')
        title_label = QLabel(project_name)
        title_label.setFont(QFont("Microsoft YaHei", 20, QFont.Weight.Bold))
        title_label.setStyleSheet("color: white; background: transparent;")
        title_layout.addWidget(title_label, 1)
        
        # 添加标题容器到主布局
        main_layout.addWidget(title_container)
        
        # 创建欢迎文本
        welcome_label = QLabel("欢迎登录")
        welcome_label.setFont(QFont("Microsoft YaHei", 16, QFont.Weight.Normal))
        welcome_label.setStyleSheet("color: #2196F3; margin: 10px 0px;")
        welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(welcome_label)
        
        # 创建表单容器
        form_container = QFrame()
        form_container.setStyleSheet("""
            QFrame {
                background-color: transparent;
                padding: 0px;
            }
        """)
        form_layout = QVBoxLayout(form_container)
        form_layout.setContentsMargins(0, 0, 0, 0)
        form_layout.setSpacing(15)
        
        # 创建输入框容器
        input_container = QFrame()
        input_container.setStyleSheet("""
            QFrame {
                background-color: transparent;
            }
        """)
        input_layout = QVBoxLayout(input_container)
        input_layout.setContentsMargins(0, 0, 0, 0)
        input_layout.setSpacing(20)
        
        # 创建用户名输入框组
        username_group = QFrame()
        username_group.setStyleSheet("""
            QFrame {
                background-color: transparent;
            }
        """)
        username_layout = QVBoxLayout(username_group)
        username_layout.setContentsMargins(0, 0, 0, 0)
        
        username_label = QLabel("用户名")
        username_label.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Medium))
        username_label.setStyleSheet("color: #666666; margin-bottom: 5px;")
        username_layout.addWidget(username_label)
        
        self.username_edit = QLineEdit()
        self.username_edit.setPlaceholderText("请输入您的用户名")
        self.username_edit.setFixedHeight(45)
        self.username_edit.setStyleSheet("""
            QLineEdit {
                background-color: %s;
                color: %s;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                padding: 12px 15px;
                font-size: 14px;
                font-family: "Microsoft YaHei", "Segoe UI";
            }
            QLineEdit:focus {
                border: 2px solid #2196F3;
                background-color: %s;
            }
        """ % ("#FFFFFF" if self.current_theme != 'dark' else "#2D2D2D", 
               "#212121" if self.current_theme != 'dark' else "#FFFFFF",
               "#F8F9FA" if self.current_theme != 'dark' else "#333333"))
        username_layout.addWidget(self.username_edit)
        
        # 创建密码输入框组
        password_group = QFrame()
        password_group.setStyleSheet("""
            QFrame {
                background-color: transparent;
            }
        """)
        password_layout = QVBoxLayout(password_group)
        password_layout.setContentsMargins(0, 0, 0, 0)
        
        password_label = QLabel("密码")
        password_label.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Medium))
        password_label.setStyleSheet("color: #666666; margin-bottom: 5px;")
        password_layout.addWidget(password_label)
        
        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText("请输入您的密码")
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setFixedHeight(45)
        self.password_edit.setStyleSheet("""
            QLineEdit {
                background-color: %s;
                color: %s;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                padding: 12px 15px;
                font-size: 14px;
                font-family: "Microsoft YaHei", "Segoe UI";
            }
            QLineEdit:focus {
                border: 2px solid #2196F3;
                background-color: %s;
            }
        """ % ("#FFFFFF" if self.current_theme != 'dark' else "#2D2D2D", 
               "#212121" if self.current_theme != 'dark' else "#FFFFFF",
               "#F8F9FA" if self.current_theme != 'dark' else "#333333"))
        password_layout.addWidget(self.password_edit)
        
        # 添加输入框到输入容器
        input_layout.addWidget(username_group)
        input_layout.addWidget(password_group)
        
        # 添加输入容器到表单布局
        form_layout.addWidget(input_container)
        
        # 创建选项容器
        options_container = QFrame()
        options_container.setStyleSheet("""
            QFrame {
                background-color: transparent;
            }
        """)
        options_layout = QHBoxLayout(options_container)
        options_layout.setContentsMargins(0, 0, 0, 0)
        
        # 创建记住密码复选框
        self.remember_password_checkbox = QCheckBox("记住密码")
        self.remember_password_checkbox.setStyleSheet("""
            QCheckBox {
                font-size: 13px;
                color: #666666;
                font-family: "Microsoft YaHei", "Segoe UI";
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #BDBDBD;
                border-radius: 4px;
                background-color: white;
            }
            QCheckBox::indicator:checked {
                background-color: #2196F3;
                border: 2px solid #2196F3;
                image: url("");
            }
            QCheckBox::indicator:checked:hover {
                background-color: #1E88E5;
                border: 2px solid #1E88E5;
            }
            QCheckBox:hover {
                color: #2196F3;
            }
        """)
        options_layout.addWidget(self.remember_password_checkbox)
        
        options_layout.addStretch()
        
        # 创建忘记密码链接（占位符）
        forgot_password_label = QLabel("<a href=\"#\" style=\"text-decoration: none; color: #2196F3;\">忘记密码？</a>")
        forgot_password_label.setFont(QFont("Microsoft YaHei", 12))
        forgot_password_label.setOpenExternalLinks(False)
        forgot_password_label.linkActivated.connect(self.on_forgot_password)
        options_layout.addWidget(forgot_password_label)
        
        # 添加选项容器到表单布局
        form_layout.addWidget(options_container)
        
        # 添加表单容器到主布局
        main_layout.addWidget(form_container)
        
        # 创建按钮容器
        button_container = QFrame()
        button_container.setStyleSheet("""
            QFrame {
                background-color: transparent;
            }
        """)
        button_layout = QHBoxLayout(button_container)
        button_layout.setContentsMargins(0, 10, 0, 0)
        button_layout.setSpacing(15)
        
        # 创建取消按钮
        cancel_button = QPushButton("取消")
        cancel_button.setFixedSize(120, 45)
        cancel_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #666666;
                border: 2px solid #BDBDBD;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
                font-family: "Microsoft YaHei", "Segoe UI";
            }
            QPushButton:hover {
                background-color: #F5F5F5;
                border: 2px solid #9E9E9E;
                color: #424242;
            }
            QPushButton:pressed {
                background-color: #E0E0E0;
                border: 2px solid #757575;
            }
        """)
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)
        
        # 创建登录按钮
        login_button = QPushButton("登录")
        login_button.setFixedSize(120, 45)
        login_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                                         stop: 0 #2196F3, stop: 1 #21CBF3);
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
                font-family: "Microsoft YaHei", "Segoe UI";
            }
            QPushButton:hover {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                                           stop: 0 #1E88E5, stop: 1 #1EC8F3);
            }
            QPushButton:pressed {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                                           stop: 0 #1976D2, stop: 1 #1EB8F3);
            }
            QPushButton:disabled {
                background: #BDBDBD;
                color: #9E9E9E;
            }
        """)
        login_button.clicked.connect(self.login)
        button_layout.addWidget(login_button)
        
        # 添加按钮容器到主布局
        main_layout.addWidget(button_container)
        
        # 创建底部提示
        footer_label = QLabel("提示: 如需登录请联系管理员开通账号")
        footer_label.setFont(QFont("Microsoft YaHei", 10))
        footer_label.setStyleSheet("color: #9E9E9E; font-style: italic; margin-top: 15px;")
        footer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(footer_label)
        
        # 设置布局
        self.setLayout(main_layout)
        
        # 设置回车键触发登录
        self.username_edit.returnPressed.connect(self.login)
        self.password_edit.returnPressed.connect(self.login)
        
        # 设置默认焦点
        self.username_edit.setFocus()
    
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
            # 处理记住密码逻辑
            if self.remember_password_checkbox.isChecked():
                self.save_remembered_password(username, password)
            else:
                self.clear_remembered_password()
            
            self.login_success.emit(user)
            self.accept()
        else:
            # 登录失败
            QMessageBox.warning(self, "登录失败", "用户名或密码错误")
            self.password_edit.clear()
            self.password_edit.setFocus()
    
    def get_password_file_path(self):
        """获取密码文件路径"""
        # 在用户目录下创建隐藏文件夹存储密码
        import platform
        if platform.system() == "Windows":
            app_data_dir = os.path.join(os.environ['APPDATA'], 'AIPaint')
        else:
            app_data_dir = os.path.join(os.path.expanduser('~'), '.aipaint')
        
        os.makedirs(app_data_dir, exist_ok=True)
        return os.path.join(app_data_dir, 'remembered_password.enc')
    
    def generate_key(self, username):
        """生成基于用户名的加密密钥"""
        # 使用用户名作为盐值生成密钥
        salt = username.encode('utf-8')
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(username.encode('utf-8')))
        return key
    
    def save_remembered_password(self, username, password):
        """保存记住的密码"""
        try:
            key = self.generate_key(username)
            fernet = Fernet(key)
            
            # 加密密码
            encrypted_password = fernet.encrypt(password.encode('utf-8'))
            
            # 保存用户名和加密密码
            data = {
                'username': username,
                'encrypted_password': base64.b64encode(encrypted_password).decode('utf-8')
            }
            
            with open(self.get_password_file_path(), 'w', encoding='utf-8') as f:
                json.dump(data, f)
            
        except Exception as e:
            print(f"保存记住密码失败: {e}")
    
    def load_remembered_password(self):
        """加载记住的密码"""
        try:
            password_file = self.get_password_file_path()
            if not os.path.exists(password_file):
                return
            
            with open(password_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            username = data.get('username', '')
            encrypted_password = data.get('encrypted_password', '')
            
            if username and encrypted_password:
                # 尝试解密密码
                key = self.generate_key(username)
                fernet = Fernet(key)
                
                decrypted_password = fernet.decrypt(base64.b64decode(encrypted_password)).decode('utf-8')
                
                # 填充用户名和密码
                self.username_edit.setText(username)
                self.password_edit.setText(decrypted_password)
                self.remember_password_checkbox.setChecked(True)
                
        except Exception as e:
            # 如果解密失败，删除损坏的文件
            try:
                os.remove(self.get_password_file_path())
            except:
                pass
            print(f"加载记住密码失败: {e}")
    
    def clear_remembered_password(self):
        """清除记住的密码"""
        try:
            password_file = self.get_password_file_path()
            if os.path.exists(password_file):
                os.remove(password_file)
        except Exception as e:
            print(f"清除记住密码失败: {e}")
    
    def on_forgot_password(self):
        """忘记密码处理"""
        QMessageBox.information(self, "忘记密码", 
                               "如需重置密码，请联系系统管理员。\n\n"
                               "管理员联系方式：\n"
                               "• 电话：请咨询相关负责人\n"
                               "• 邮箱：admin@example.com\n"
                               "• 工作时间：周一至周五 9:00-18:00")
