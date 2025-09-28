from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox,
    QFrame, QFileDialog
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon, QPixmap, QFont, QPainter, QPainterPath
from ..core.user_manager import UserManager
from ..core.storage import StorageManager
from ..utils.image_utils import is_valid_image
from ..utils.config_utils import ConfigManager

class ProfileDialog(QDialog):
    """用户资料对话框"""
    
    # 资料更新信号
    profile_updated = pyqtSignal(dict)
    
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
        """初始化用户资料对话框
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        
        # 设置窗口属性
        self.setWindowTitle("个人资料")
        self.setFixedSize(500, 500)  # 增加高度以容纳更好的布局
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
        
        # 初始化存储管理器
        self.storage_manager = StorageManager()
        
        # 获取当前用户
        self.user = self.user_manager.get_current_user()
        
        # 获取当前主题
        self.config_manager = ConfigManager()
        self.current_theme = self.config_manager.get_config('ui.theme') or 'light'
        
        # 头像文件路径
        self.avatar_file = None
        
        # 创建界面
        self.init_ui()
    
    def init_ui(self):
        """初始化界面"""
        # 创建主布局
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(30, 30, 30, 25)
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
                    border-radius: 8px;
                    padding: 8px 12px;
                    font-size: 14px;
                }
                QLineEdit:focus {
                    border: 1px solid #64B5F6;
                    background-color: #3D3D3D;
                }
                QPushButton {
                    border-radius: 8px;
                    font-weight: bold;
                    font-size: 14px;
                    padding: 10px 20px;
                }
            """)
        else:
            self.setStyleSheet("""
                QDialog {
                    background-color: #FFFFFF;
                    color: #212121;
                    border-radius: 12px;
                }
                QLabel {
                    color: #212121;
                }
                QLineEdit {
                    background-color: #FAFAFA;
                    color: #212121;
                    border: 1px solid #E0E0E0;
                    border-radius: 8px;
                    padding: 8px 12px;
                    font-size: 14px;
                }
                QLineEdit:focus {
                    border: 1px solid #2196F3;
                    background-color: #FFFFFF;
                }
                QPushButton {
                    border-radius: 8px;
                    font-weight: bold;
                    font-size: 14px;
                    padding: 10px 20px;
                }
            """)
        
        # 创建标题标签
        title_label = QLabel("个人资料")
        title_label.setFont(QFont("", 24, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #2196F3; margin-bottom: 15px;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)
        
        # 创建头像布局
        avatar_layout = QHBoxLayout()
        avatar_layout.setContentsMargins(0, 10, 0, 20)
        avatar_layout.setSpacing(20)
        
        # 创建头像标签
        self.avatar_label = QLabel()
        self.avatar_label.setFixedSize(120, 120)
        self.avatar_label.setStyleSheet("""
            QLabel {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 #F5F5F5, stop: 1 #EEEEEE);
                border: 3px solid #E0E0E0;
                border-radius: 60px;
            }
        """)
        self.avatar_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 设置头像
        self.update_avatar_display()
        
        avatar_layout.addWidget(self.avatar_label)
        
        # 创建头像按钮布局
        avatar_buttons_layout = QVBoxLayout()
        avatar_buttons_layout.setContentsMargins(0, 0, 0, 0)
        avatar_buttons_layout.setSpacing(12)
        
        # 添加一个占位符来增加上边距，使按钮往下移动
        avatar_buttons_layout.addSpacing(40)
        
        # 创建上传头像按钮
        upload_avatar_button = QPushButton("上传头像")
        upload_avatar_button.setFixedSize(120, 40)
        upload_avatar_button.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #1E88E5;
            }
            QPushButton:pressed {
                background-color: #1976D2;
            }
            QPushButton:disabled {
                background-color: #BBDEFB;
                color: #757575;
            }
        """)
        upload_avatar_button.clicked.connect(self.upload_avatar)
        avatar_buttons_layout.addWidget(upload_avatar_button)
        
        # 将头像按钮布局添加到头像布局中
        avatar_layout.addLayout(avatar_buttons_layout)
        
        # 添加头像布局到主布局
        main_layout.addLayout(avatar_layout)
        
        # 创建分隔线
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        separator.setStyleSheet("background-color: #EEEEEE; max-height: 1px; margin: 10px 0;")
        main_layout.addWidget(separator)
        
        # 创建表单布局
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form_layout.setVerticalSpacing(15)
        form_layout.setHorizontalSpacing(15)
        
        # 创建用户名标签
        username_label = QLabel(self.user['username'])
        username_label.setStyleSheet("""
            QLabel {
                font-weight: bold;
                font-size: 16px;
                color: #424242;
                background-color: #F5F5F5;
                border-radius: 6px;
                padding: 8px 12px;
                border: 1px solid #E0E0E0;
            }
        """)
        form_layout.addRow("用户名:", username_label)
        
        # 创建昵称输入框
        self.nickname_edit = QLineEdit()
        self.nickname_edit.setText(self.user.get('nickname', ''))
        self.nickname_edit.setPlaceholderText("请输入昵称")
        self.nickname_edit.setFixedHeight(45)
        self.nickname_edit.setStyleSheet("""
            QLineEdit {
                padding: 10px 15px;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                font-size: 14px;
                background-color: #FAFAFA;
            }
            QLineEdit:focus {
                border: 2px solid #2196F3;
                background-color: #FFFFFF;
            }
            QLineEdit::placeholder {
                color: #9E9E9E;
                font-style: italic;
            }
        """)
        form_layout.addRow("昵称:", self.nickname_edit)
        
        # 创建邮箱输入框
        self.email_edit = QLineEdit()
        self.email_edit.setText(self.user.get('email', ''))
        self.email_edit.setPlaceholderText("请输入邮箱")
        self.email_edit.setFixedHeight(45)
        self.email_edit.setStyleSheet("""
            QLineEdit {
                padding: 10px 15px;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                font-size: 14px;
                background-color: #FAFAFA;
            }
            QLineEdit:focus {
                border: 2px solid #2196F3;
                background-color: #FFFFFF;
            }
            QLineEdit::placeholder {
                color: #9E9E9E;
                font-style: italic;
            }
        """)
        form_layout.addRow("邮箱:", self.email_edit)
        
        # 添加表单布局到主布局
        main_layout.addLayout(form_layout)
        
        # 添加伸缩项
        main_layout.addStretch()
        
        # 创建按钮布局
        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(0, 20, 0, 0)
        button_layout.setSpacing(15)
        
        # 添加伸缩项
        button_layout.addStretch()
        
        # 创建取消按钮
        cancel_button = QPushButton("取消")
        cancel_button.setFixedSize(120, 45)
        cancel_button.setStyleSheet("""
            QPushButton {
                background-color: #F5F5F5;
                color: #424242;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #EEEEEE;
                border-color: #BDBDBD;
            }
            QPushButton:pressed {
                background-color: #E0E0E0;
            }
        """)
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)
        
        # 创建保存按钮
        save_button = QPushButton("保存")
        save_button.setFixedSize(120, 45)
        save_button.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 8px;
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
        save_button.clicked.connect(self.save_profile)
        button_layout.addWidget(save_button)
        
        # 添加按钮布局到主布局
        main_layout.addLayout(button_layout)
        
        # 设置布局
        self.setLayout(main_layout)
    
    def update_avatar_display(self):
        """更新头像显示"""
        avatar_url = self.user.get('avatar_url')
        
        if avatar_url:
            try:
                # 从网络加载头像
                import requests
                from io import BytesIO
                
                response = requests.get(avatar_url)
                if response.status_code == 200:
                    pixmap = QPixmap()
                    pixmap.loadFromData(response.content)
                    
                    # 裁剪为圆形
                    pixmap = pixmap.scaled(120, 120, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
                    
                    # 创建圆形蒙版
                    rounded_pixmap = QPixmap(120, 120)
                    rounded_pixmap.fill(Qt.GlobalColor.transparent)  # 填充透明背景
                    
                    # 创建画笔
                    painter = QPainter(rounded_pixmap)
                    painter.setRenderHint(QPainter.RenderHint.Antialiasing)  # 抗锯齿
                    
                    # 创建圆形路径
                    path = QPainterPath()
                    path.addEllipse(0, 0, 120, 120)
                    
                    # 裁剪为圆形
                    painter.setClipPath(path)
                    
                    # 绘制图像
                    painter.drawPixmap(0, 0, pixmap)
                    
                    # 结束绘制
                    painter.end()
                    
                    self.avatar_label.setPixmap(rounded_pixmap)
                    return
            except Exception as e:
                print(f"加载头像失败: {str(e)}")
        
        # 显示默认头像
        self.avatar_label.setText("无头像")
    
    def upload_avatar(self):
        """上传头像"""
        # 选择图片文件
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择头像", "", "图片文件 (*.png *.jpg *.jpeg *.bmp)"
        )
        
        if not file_path:
            return
        
        # 检查图片是否有效
        if not is_valid_image(file_path):
            QMessageBox.warning(self, "警告", "无效的图片文件")
            return
        
        # 保存头像文件路径
        self.avatar_file = file_path
        
        # 显示头像
        pixmap = QPixmap(file_path)
        pixmap = pixmap.scaled(120, 120, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
        
        # 创建圆形蒙版
        rounded_pixmap = QPixmap(120, 120)
        rounded_pixmap.fill(Qt.GlobalColor.transparent)  # 填充透明背景
        
        # 创建画笔
        painter = QPainter(rounded_pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)  # 抗锯齿
        
        # 创建圆形路径
        path = QPainterPath()
        path.addEllipse(0, 0, 120, 120)
        
        # 裁剪为圆形
        painter.setClipPath(path)
        
        # 绘制图像
        painter.drawPixmap(0, 0, pixmap)
        
        # 结束绘制
        painter.end()
        
        self.avatar_label.setPixmap(rounded_pixmap)
    
    def save_profile(self):
        """保存个人资料"""
        # 获取输入
        nickname = self.nickname_edit.text().strip()
        email = self.email_edit.text().strip()
        
        # 上传头像（与用户资料更新分离，确保头像始终能上传）
        avatar_updated = False
        if self.avatar_file:
            try:
                # 上传头像到对象存储，使用avatar_前缀
                avatar_url = self.storage_manager.upload_image(self.avatar_file, prefix='avatar/')
                
                if avatar_url:
                    print(f"头像上传成功，URL: {avatar_url}")
                    # 更新用户头像
                    success = self.user_manager.update_user_avatar(self.user['id'], avatar_url)
                    
                    if success:
                        print(f"头像URL已更新到数据库")
                        avatar_updated = True
                    else:
                        QMessageBox.warning(self, "警告", "更新头像到数据库失败")
                else:
                    # 检查配置是否完整
                    tos_config = self.config_manager.get_config('storage.tos')
                    if not tos_config or not all([tos_config.get('access_key'), tos_config.get('secret_key'), tos_config.get('bucket_name')]):
                        QMessageBox.warning(self, "警告", "头像上传配置不完整，请在设置中检查TOS配置")
                    else:
                        QMessageBox.warning(self, "警告", "头像上传失败，未获取到URL")
            except Exception as e:
                print(f"上传头像异常: {str(e)}")
                # 更详细的错误提示
                error_msg = f"上传头像失败: {str(e)}"
                # 检查是否是网络问题
                if "Connection refused" in str(e) or "ConnectTimeout" in str(e):
                    error_msg += "\n可能是网络连接问题，请检查网络连接和TOS配置。"
                QMessageBox.warning(self, "警告", error_msg)
        
        # 更新用户资料
        profile_success = self.user_manager.update_user_profile(self.user['id'], nickname, email)
        
        # 至少需要有一样更新成功
        if not profile_success and not avatar_updated:
            QMessageBox.warning(self, "警告", "更新个人资料失败")
            return
        
        # 获取更新后的用户信息
        updated_user = self.user_manager.get_current_user()
        
        # 发送资料更新信号
        self.profile_updated.emit(updated_user)
        
        # 显示成功消息
        QMessageBox.information(self, "成功", "个人资料已更新")
        
        # 关闭对话框
        self.accept()
