from PyQt6.QtCore import QPropertyAnimation, QEasingCurve, QObject, pyqtProperty, pyqtSignal
from PyQt6.QtWidgets import QWidget, QGraphicsOpacityEffect
from PyQt6.QtGui import QColor, QPalette


class AnimationUtils:
    """动画工具类，提供各种UI动画效果"""
    
    @staticmethod
    def fade_in(widget, duration=300):
        """淡入动画效果
        
        Args:
            widget: 要添加动画的控件
            duration: 动画持续时间(毫秒)
        """
        # 创建透明度效果
        opacity_effect = QGraphicsOpacityEffect()
        widget.setGraphicsEffect(opacity_effect)
        
        # 创建动画
        animation = QPropertyAnimation(opacity_effect, b"opacity")
        animation.setDuration(duration)
        animation.setStartValue(0.0)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.Type.InOutQuad)
        
        # 启动动画
        animation.start()
        
        # 动画结束后清理效果
        animation.finished.connect(lambda: widget.setGraphicsEffect(None))
        
        return animation
    
    @staticmethod
    def fade_out(widget, duration=300):
        """淡出动画效果
        
        Args:
            widget: 要添加动画的控件
            duration: 动画持续时间(毫秒)
        """
        # 创建透明度效果
        opacity_effect = QGraphicsOpacityEffect()
        widget.setGraphicsEffect(opacity_effect)
        
        # 创建动画
        animation = QPropertyAnimation(opacity_effect, b"opacity")
        animation.setDuration(duration)
        animation.setStartValue(1.0)
        animation.setEndValue(0.0)
        animation.setEasingCurve(QEasingCurve.Type.InOutQuad)
        
        # 启动动画
        animation.start()
        
        return animation
    
    @staticmethod
    def color_transition(widget, start_color, end_color, duration=300):
        """颜色过渡动画效果
        
        Args:
            widget: 要添加动画的控件
            start_color: 起始颜色 (QColor)
            end_color: 结束颜色 (QColor)
            duration: 动画持续时间(毫秒)
        """
        # 创建颜色动画对象
        color_animation = ColorAnimation(widget)
        
        # 创建动画
        animation = QPropertyAnimation(color_animation, b"color")
        animation.setDuration(duration)
        animation.setStartValue(start_color)
        animation.setEndValue(end_color)
        animation.setEasingCurve(QEasingCurve.Type.InOutQuad)
        
        # 启动动画
        animation.start()
        
        return animation
    
    @staticmethod
    def slide_in(widget, direction="left", duration=300):
        """滑入动画效果
        
        Args:
            widget: 要添加动画的控件
            direction: 滑入方向 ("left", "right", "top", "bottom")
            duration: 动画持续时间(毫秒)
        """
        # 保存原始几何位置
        original_geometry = widget.geometry()
        
        # 根据方向设置起始位置
        if direction == "left":
            widget.move(-widget.width(), widget.y())
        elif direction == "right":
            widget.move(widget.parent().width(), widget.y())
        elif direction == "top":
            widget.move(widget.x(), -widget.height())
        elif direction == "bottom":
            widget.move(widget.x(), widget.parent().height())
        
        # 创建位置动画
        animation = QPropertyAnimation(widget, b"geometry")
        animation.setDuration(duration)
        animation.setStartValue(widget.geometry())
        animation.setEndValue(original_geometry)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        # 启动动画
        animation.start()
        
        return animation


class ColorAnimation(QObject):
    """颜色动画类，用于处理颜色属性动画"""
    
    # 颜色变化信号
    colorChanged = pyqtSignal(QColor)
    
    def __init__(self, widget):
        """初始化颜色动画对象
        
        Args:
            widget: 要应用颜色动画的控件
        """
        super().__init__()
        self._color = QColor()
        self.widget = widget
    
    @pyqtProperty(QColor)
    def color(self):
        """获取当前颜色"""
        return self._color
    
    @color.setter
    def color(self, color):
        """设置颜色并更新控件
        
        Args:
            color: 新颜色 (QColor)
        """
        self._color = color
        self.update_widget_color(color)
        self.colorChanged.emit(color)
    
    def update_widget_color(self, color):
        """更新控件颜色
        
        Args:
            color: 要设置的颜色 (QColor)
        """
        if isinstance(self.widget, QWidget):
            palette = self.widget.palette()
            palette.setColor(QPalette.ColorRole.WindowText, color)
            self.widget.setPalette(palette)
            self.widget.update()