from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel,
    QPushButton, QMenu, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon, QPixmap, QFont, QCursor, QAction, QPainter, QBrush, QPen, QColor, QPainterPath
from ..core.user_manager import UserManager
 

class UserInfoWidget(QWidget):
    """用户信息显示组件，显示在主窗口右上角"""
    
    # 信号
    login_clicked = pyqtSignal()
    logout_clicked = pyqtSignal()
    profile_clicked = pyqtSignal()
    
    def __init__(self, parent=None):
        """初始化用户信息组件
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        
        # 初始化用户管理器
        self.user_manager = UserManager.get_instance()
        
        
        # 创建界面
        self.init_ui()
        
        # 更新用户信息显示
        self.update_display()
    
    def init_ui(self):
        """初始化界面"""
        # 创建主布局
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(10)
        
        # 创建用户信息布局
        self.user_layout = QVBoxLayout()  # 改为垂直布局
        self.user_layout.setContentsMargins(0, 0, 0, 0)
        self.user_layout.setSpacing(2)
        
        # 创建用户信息顶部布局（头像和用户名）
        user_top_layout = QHBoxLayout()
        user_top_layout.setContentsMargins(0, 0, 0, 0)
        user_top_layout.setSpacing(5)
        
        # 创建头像标签
        self.avatar_label = QLabel()
        self.avatar_label.setFixedSize(24, 24)
        self.avatar_label.setStyleSheet("""
            QLabel {
                background-color: transparent;
                border: none;
                border-radius: 12px;
            }
        """)
        self.avatar_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        user_top_layout.addWidget(self.avatar_label)

        # 头像点击仅打开个人资料，由主窗口处理 profile_clicked
        
        # 创建用户名标签
        self.username_label = QLabel("未登录")
        self.username_label.setStyleSheet("""
            QLabel {
                color: #424242;
                font-size: 13px;
                font-weight: bold;
            }
        """)
        user_top_layout.addWidget(self.username_label)
        
        # 保持顶部布局简洁，不在此处放上传按钮

        # 添加用户顶部布局到用户信息布局
        self.user_layout.addLayout(user_top_layout)
        
        # 创建用户信息底部布局（图片计数和剩余次数）
        user_bottom_layout = QHBoxLayout()
        user_bottom_layout.setContentsMargins(0, 0, 0, 0)
        user_bottom_layout.setSpacing(10)
        
        # 创建图片计数标签
        self.count_label = QLabel("已生成: 0张")
        self.count_label.setStyleSheet("""
            QLabel {
                color: #FF9800;
                font-size: 11px;
                font-weight: bold;
            }
        """)
        user_bottom_layout.addWidget(self.count_label)
        
        # 创建剩余次数标签
        self.credits_label = QLabel("剩余: 20次")
        self.credits_label.setStyleSheet("""
            QLabel {
                color: #4CAF50;
                font-size: 11px;
                font-weight: bold;
            }
        """)
        user_bottom_layout.addWidget(self.credits_label)
        
        # 添加用户底部布局到用户信息布局
        self.user_layout.addLayout(user_bottom_layout)
        
        # 创建分隔线
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.VLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        separator.setStyleSheet("background-color: #E0E0E0; max-width: 1px;")
        
        # 添加用户信息布局到主布局
        main_layout.addLayout(self.user_layout)
        main_layout.addWidget(separator)
        
        # 设置布局
        self.setLayout(main_layout)
        
        # 设置鼠标悬停样式
        self.setStyleSheet("""
            UserInfoWidget {
                background-color: transparent;
            }
            UserInfoWidget:hover {
                background-color: rgba(0, 0, 0, 0.05);
                border-radius: 4px;
            }
        """)
        
        # 设置鼠标形状
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        # 设置上下文菜单策略
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
    
    def update_display(self):
        """更新用户信息显示"""
        # 获取当前用户
        user = self.user_manager.get_current_user()
        
        if user:
            # 已登录
            self.username_label.setText(user.get('nickname') or user.get('username'))
            
            # 设置头像
            avatar_url = user.get('avatar_url')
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
                        pixmap = pixmap.scaled(24, 24, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
                        
                        # 创建圆形蒙版
                        
                        # 创建一个空白的圆形图像
                        rounded_pixmap = QPixmap(24, 24)
                        rounded_pixmap.fill(Qt.GlobalColor.transparent)  # 填充透明背景
                        
                        # 创建画笔
                        painter = QPainter(rounded_pixmap)
                        painter.setRenderHint(QPainter.RenderHint.Antialiasing)  # 抗锯齿
                        
                        # 创建圆形路径
                        path = QPainterPath()
                        path.addEllipse(0, 0, 24, 24)
                        
                        # 裁剪为圆形
                        painter.setClipPath(path)
                        
                        # 绘制图像
                        painter.drawPixmap(0, 0, pixmap)
                        
                        # 结束绘制
                        painter.end()
                        
                        self.avatar_label.setPixmap(rounded_pixmap)
                    else:
                        self.avatar_label.setText("")
                except Exception as e:
                    print(f"加载头像失败: {str(e)}")
                    self.avatar_label.setText("")
            else:
                self.avatar_label.setText("")
            
            # 更新图片计数
            count = self.user_manager.count_user_generation_records(user['id'])
            self.count_label.setText(f"已生成: {count}张")
            
            # 更新剩余次数
            credits = user.get('credits', 20)  # 默认20次
            self.credits_label.setText(f"剩余: {credits}次")
        else:
            # 未登录
            self.username_label.setText("未登录")
            self.avatar_label.setText("")
            self.count_label.setText("已生成: 0张")
            self.credits_label.setText("剩余: 0次")
        
        # 应用主题
        self.apply_theme()

    
    def apply_theme(self, theme='light'):
        """应用主题"""
        if theme == 'dark':
            # 暗色主题
            self.username_label.setStyleSheet("""
                QLabel {
                    color: #FFFFFF;
                    font-size: 13px;
                    font-weight: bold;
                }
            """)
            # 其他组件也适应暗色，但这里主要用户名和头像背景已透明
        else:
            # 浅色主题
            self.username_label.setStyleSheet("""
                QLabel {
                    color: #424242;
                    font-size: 13px;
                    font-weight: bold;
                }
            """)
        
        # 更新计数标签颜色适应主题
        if theme == 'dark':
            self.count_label.setStyleSheet("""
                QLabel {
                    color: #FF9800;
                    font-size: 11px;
                    font-weight: bold;
                }
            """)
            self.credits_label.setStyleSheet("""
                QLabel {
                    color: #4CAF50;
                    font-size: 11px;
                    font-weight: bold;
                }
            """)
        else:
            self.count_label.setStyleSheet("""
                QLabel {
                    color: #FF9800;
                    font-size: 11px;
                    font-weight: bold;
                }
            """)
            self.credits_label.setStyleSheet("""
                QLabel {
                    color: #4CAF50;
                    font-size: 11px;
                    font-weight: bold;
                }
            """)
        
    
    def mousePressEvent(self, event):
        """鼠标按下事件
        
        Args:
            event: 事件对象
        """
        if event.button() == Qt.MouseButton.LeftButton:
            # 左键点击（非头像处）
            if self.user_manager.is_logged_in():
                self.profile_clicked.emit()
            else:
                self.login_clicked.emit()
    
    
    
    def show_context_menu(self, pos):
        """显示上下文菜单
        
        Args:
            pos: 位置
        """
        menu = QMenu(self)
        
        if self.user_manager.is_logged_in():
            # 已登录
            profile_action = QAction("个人资料", self)
            profile_action.triggered.connect(self.profile_clicked.emit)
            menu.addAction(profile_action)
            
            menu.addSeparator()
            
            logout_action = QAction("退出登录", self)
            logout_action.triggered.connect(self.logout_clicked.emit)
            menu.addAction(logout_action)
        else:
            # 未登录
            login_action = QAction("登录", self)
            login_action.triggered.connect(self.login_clicked.emit)
            menu.addAction(login_action)
        
        # 显示菜单
        menu.exec(QCursor.pos())
