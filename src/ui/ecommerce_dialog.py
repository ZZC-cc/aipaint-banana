from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QListWidget, QListWidgetItem, QGroupBox, QDialogButtonBox
)
from PyQt6.QtCore import Qt, pyqtSignal


class EcommerceImageTypeDialog(QDialog):
    """电商图片类型选择对话框"""
    
    # 自定义信号，用于返回选择的图片类型
    type_selected = pyqtSignal(str)
    
    def __init__(self, parent=None):
        """初始化电商图片类型选择对话框
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        self.setWindowTitle("选择电商图片类型")
        self.setMinimumSize(500, 400)
        self.init_ui()
        
    def init_ui(self):
        """初始化界面"""
        # 创建主布局
        main_layout = QVBoxLayout()
        
        # 添加说明标签
        description_label = QLabel("请选择要生成的电商图片类型:")
        description_label.setStyleSheet("font-weight: bold; font-size: 14px; margin-bottom: 10px;")
        main_layout.addWidget(description_label)
        
        # 创建图片类型列表
        self.type_list = QListWidget()
        self.type_list.setStyleSheet("""
            QListWidget {
                border: 1px solid #BDBDBD;
                border-radius: 5px;
                padding: 5px;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #E0E0E0;
            }
            QListWidget::item:selected {
                background-color: #E3F2FD;
                color: #1976D2;
            }
        """)
        
        # 添加电商图片类型
        self.add_image_type("主图", "展示产品主要特点的图片，通常作为商品页面的第一张图")
        self.add_image_type("场景图", "在实际使用场景中展示产品，帮助客户想象产品在生活中的应用")
        self.add_image_type("模特图", "由模特展示产品，适用于服装、配饰等穿戴类商品")
        self.add_image_type("细节图", "展示产品细节、材质、工艺等特写图片")
        self.add_image_type("组合图", "展示产品的多种颜色、款式或搭配组合")
        self.add_image_type("尺寸图", "展示产品的尺寸、规格等信息，通常包含测量数据")
        self.add_image_type("包装图", "展示产品的包装、配件、赠品等")
        self.add_image_type("对比图", "展示产品与竞品或其他参照物的对比")
        self.add_image_type("功能图", "展示产品的功能、使用方法等")
        self.add_image_type("白底图", "纯白背景下的产品图片，突出产品本身")
        
        # 默认选择第一项
        self.type_list.setCurrentRow(0)
        
        # 双击项目时确认选择
        self.type_list.itemDoubleClicked.connect(self.accept_selection)
        
        main_layout.addWidget(self.type_list)
        
        # 创建按钮组 - 自定义按钮顺序和文本
        button_box = QDialogButtonBox()
        
        # 创建取消按钮（左侧）
        cancel_button = button_box.addButton("取消", QDialogButtonBox.ButtonRole.RejectRole)
        cancel_button.clicked.connect(self.reject)
        
        # 创建确定按钮（右侧）
        ok_button = button_box.addButton("确定", QDialogButtonBox.ButtonRole.AcceptRole)
        ok_button.clicked.connect(self.accept_selection)
        
        main_layout.addWidget(button_box)
        
        # 设置布局
        self.setLayout(main_layout)
    
    def add_image_type(self, type_name, description):
        """添加图片类型到列表
        
        Args:
            type_name: 类型名称
            description: 类型描述
        """
        item = QListWidgetItem(f"{type_name} - {description}")
        item.setData(Qt.ItemDataRole.UserRole, type_name)
        self.type_list.addItem(item)
    
    def accept_selection(self):
        """接受选择"""
        current_item = self.type_list.currentItem()
        if current_item:
            # 获取选择的类型
            selected_type = current_item.data(Qt.ItemDataRole.UserRole)
            # 先关闭对话框
            self.accept()
            # 然后发送信号（使用QTimer确保对话框已关闭）
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(0, lambda: self.type_selected.emit(selected_type))
