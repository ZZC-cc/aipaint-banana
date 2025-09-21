from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, 
    QPushButton, QScrollArea, QSizePolicy, QDialog
)
from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QPixmap, QImage
from PIL import Image, ImageQt
import os

class ImageViewer(QDialog):
    """图片查看器对话框，用于放大查看图片"""
    
    def __init__(self, image_path=None, image_data=None, parent=None):
        """初始化图片查看器
        
        Args:
            image_path: 图片路径
            image_data: 图片数据 (PIL.Image)
            parent: 父窗口
        """
        super().__init__(parent)
        self.setWindowTitle("图片查看器")
        self.setMinimumSize(800, 600)
        
        # 创建布局
        layout = QVBoxLayout()
        
        # 创建图片标签
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        
        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidget(self.image_label)
        scroll_area.setWidgetResizable(True)
        
        # 添加到布局
        layout.addWidget(scroll_area)
        
        # 创建按钮布局
        button_layout = QHBoxLayout()
        
        # 创建保存按钮
        self.save_button = QPushButton("保存图片")
        self.save_button.clicked.connect(self.save_image)
        button_layout.addWidget(self.save_button)
        
        # 创建关闭按钮
        close_button = QPushButton("关闭")
        close_button.clicked.connect(self.close)
        button_layout.addWidget(close_button)
        
        # 添加按钮布局到主布局
        layout.addLayout(button_layout)
        
        # 设置布局
        self.setLayout(layout)
        
        # 存储图片数据
        self.image_path = image_path
        self.image_data = image_data
        
        # 显示图片
        self.display_image()
    
    def display_image(self):
        """显示图片"""
        if self.image_path and os.path.exists(self.image_path):
            # 从文件加载图片
            pixmap = QPixmap(self.image_path)
            self.image_label.setPixmap(pixmap.scaled(
                self.image_label.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            ))
        elif self.image_data:
            # 从PIL.Image转换为QPixmap
            if isinstance(self.image_data, Image.Image):
                qimage = ImageQt.ImageQt(self.image_data)
                pixmap = QPixmap.fromImage(qimage)
                self.image_label.setPixmap(pixmap.scaled(
                    self.image_label.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                ))
    
    def resizeEvent(self, event):
        """窗口大小改变时调整图片大小"""
        super().resizeEvent(event)
        self.display_image()
    
    def save_image(self):
        """保存图片"""
        from PyQt6.QtWidgets import QFileDialog
        
        # 获取保存路径
        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存图片", "", "图片文件 (*.png *.jpg *.jpeg *.webp)"
        )
        
        if not file_path:
            return
            
        # 保存图片
        if self.image_path and os.path.exists(self.image_path):
            # 从原始文件复制
            import shutil
            try:
                shutil.copy2(self.image_path, file_path)
            except Exception as e:
                from PyQt6.QtWidgets import QMessageBox
                QMessageBox.critical(self, "保存失败", f"保存图片失败: {e}")
        elif self.image_data:
            # 保存PIL.Image
            try:
                self.image_data.save(file_path)
            except Exception as e:
                from PyQt6.QtWidgets import QMessageBox
                QMessageBox.critical(self, "保存失败", f"保存图片失败: {e}")


class ThumbnailWidget(QWidget):
    """缩略图小部件，用于显示缩略图和提供交互"""
    
    # 自定义信号
    clicked = pyqtSignal()  # 点击信号（保留兼容性）
    doubleClicked = pyqtSignal()  # 双击信号
    delete_requested = pyqtSignal()  # 删除请求信号
    
    def __init__(self, image_path=None, image_data=None, size=(150, 150), parent=None):
        """初始化缩略图小部件
        
        Args:
            image_path: 图片路径
            image_data: 图片数据 (PIL.Image)
            size: 缩略图尺寸 (宽, 高)
            parent: 父窗口
        """
        super().__init__(parent)
        
        # 存储图片数据
        self.image_path = image_path
        self.image_data = image_data
        self.thumbnail_size = size
        
        # 创建布局
        layout = QVBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)
        
        # 创建图片标签
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setMinimumSize(QSize(*size))
        self.image_label.setMaximumSize(QSize(*size))
        self.image_label.setStyleSheet("border: 1px solid #cccccc; border-radius: 4px;")
        
        # 添加到布局
        layout.addWidget(self.image_label)
        
        # 创建删除按钮
        self.delete_button = QPushButton("删除")
        self.delete_button.setStyleSheet("QPushButton { background-color: #f44336; color: white; }")
        self.delete_button.clicked.connect(self.delete_requested.emit)
        
        # 添加到布局
        layout.addWidget(self.delete_button)
        
        # 设置布局
        self.setLayout(layout)
        
        # 显示缩略图
        self.display_thumbnail()
    
    def display_thumbnail(self):
        """显示缩略图"""
        if self.image_path and os.path.exists(self.image_path):
            # 从文件加载图片
            pixmap = QPixmap(self.image_path)
            self.image_label.setPixmap(pixmap.scaled(
                self.thumbnail_size[0], self.thumbnail_size[1],
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            ))
        elif self.image_data:
            # 从PIL.Image转换为QPixmap
            if isinstance(self.image_data, Image.Image):
                # 创建缩略图
                thumb = self.image_data.copy()
                thumb.thumbnail(self.thumbnail_size, Image.Resampling.LANCZOS)
                
                qimage = ImageQt.ImageQt(thumb)
                pixmap = QPixmap.fromImage(qimage)
                self.image_label.setPixmap(pixmap)
    
    def mousePressEvent(self, event):
        """鼠标点击事件"""
        super().mousePressEvent(event)
        self.clicked.emit()
        
    def mouseDoubleClickEvent(self, event):
        """鼠标双击事件"""
        super().mouseDoubleClickEvent(event)
        self.doubleClicked.emit()


class ThumbnailScrollArea(QScrollArea):
    """缩略图滚动区域，用于显示多个缩略图"""
    
    def __init__(self, parent=None):
        """初始化缩略图滚动区域
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        
        # 设置滚动区域属性
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # 创建内容小部件
        self.content_widget = QWidget()
        
        # 创建水平布局
        self.layout = QHBoxLayout(self.content_widget)
        self.layout.setContentsMargins(10, 10, 10, 10)
        self.layout.setSpacing(10)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
        
        # 设置内容小部件
        self.setWidget(self.content_widget)
        
        # 存储缩略图小部件列表
        self.thumbnails = []
    
    def add_thumbnail(self, image_path=None, image_data=None, size=(150, 150)):
        """添加缩略图
        
        Args:
            image_path: 图片路径
            image_data: 图片数据 (PIL.Image)
            size: 缩略图尺寸 (宽, 高)
            
        Returns:
            ThumbnailWidget: 创建的缩略图小部件
        """
        # 创建缩略图小部件
        thumbnail = ThumbnailWidget(image_path, image_data, size, self)
        
        # 添加到布局
        self.layout.addWidget(thumbnail)
        
        # 添加到列表
        self.thumbnails.append(thumbnail)
        
        return thumbnail
    
    def remove_thumbnail(self, thumbnail):
        """移除缩略图
        
        Args:
            thumbnail: 要移除的缩略图小部件
        """
        if thumbnail in self.thumbnails:
            # 从布局中移除
            self.layout.removeWidget(thumbnail)
            
            # 从列表中移除
            self.thumbnails.remove(thumbnail)
            
            # 删除小部件
            thumbnail.deleteLater()
    
    def clear_thumbnails(self):
        """清除所有缩略图"""
        # 复制列表，避免在迭代过程中修改
        thumbnails = self.thumbnails.copy()
        
        for thumbnail in thumbnails:
            self.remove_thumbnail(thumbnail)
    
    def get_thumbnail_count(self):
        """获取缩略图数量
        
        Returns:
            int: 缩略图数量
        """
        return len(self.thumbnails)
