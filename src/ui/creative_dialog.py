from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextEdit, QLineEdit, QDialogButtonBox, QGroupBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont


class CreativeDialog(QDialog):
    """AI创意建议对话框"""
    
    # 自定义信号，用于返回生成的提示词
    prompt_generated = pyqtSignal(str)
    
    def __init__(self, parent=None, ai_assistant=None):
        """初始化创意建议对话框
        
        Args:
            parent: 父窗口
            ai_assistant: AI助手实例
        """
        super().__init__(parent)
        self.ai_assistant = ai_assistant
        self.current_prompt = ""
        
        self.setWindowTitle("AI创意建议")
        self.setMinimumSize(600, 500)
        self.setModal(True)
        self.init_ui()
        
    def init_ui(self):
        """初始化界面"""
        # 创建主布局
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # 添加标题
        title_label = QLabel("AI创意建议生成器")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #1976D2;
                margin-bottom: 10px;
            }
        """)
        main_layout.addWidget(title_label)
        
        # 创建用户输入区域
        input_group = QGroupBox("描述您的需求")
        input_layout = QVBoxLayout()
        
        # 添加说明文字
        desc_label = QLabel("请描述您想要生成什么样的图片创意：")
        desc_label.setStyleSheet("font-size: 14px; color: #424242; margin-bottom: 8px;")
        input_layout.addWidget(desc_label)
        
        # 创建用户输入框
        self.user_input_edit = QTextEdit()
        self.user_input_edit.setPlaceholderText("例如：我想要生成一个科幻风格的机器人，具有未来感的设计...")
        self.user_input_edit.setMaximumHeight(100)
        self.user_input_edit.setStyleSheet("""
            QTextEdit {
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
                background-color: #FAFAFA;
            }
            QTextEdit:focus {
                border-color: #2196F3;
                background-color: white;
            }
        """)
        input_layout.addWidget(self.user_input_edit)
        
        input_group.setLayout(input_layout)
        main_layout.addWidget(input_group)
        
        # 创建生成按钮
        generate_layout = QHBoxLayout()
        generate_layout.addStretch()
        
        self.generate_button = QPushButton("🤖 生成创意建议")
        self.generate_button.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border-radius: 8px;
                padding: 12px 24px;
                font-weight: bold;
                font-size: 14px;
                min-width: 150px;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
            QPushButton:pressed {
                background-color: #EF6C00;
            }
            QPushButton:disabled {
                background-color: #FFCC80;
                color: #E0E0E0;
            }
        """)
        self.generate_button.clicked.connect(self.generate_creative_idea)
        generate_layout.addWidget(self.generate_button)
        generate_layout.addStretch()
        
        main_layout.addLayout(generate_layout)
        
        # 创建AI生成结果区域
        result_group = QGroupBox("AI生成的创意建议")
        result_layout = QVBoxLayout()
        
        # 添加状态标签
        self.status_label = QLabel("请先描述您的需求，然后点击生成按钮")
        self.status_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                color: #757575;
                font-style: italic;
                margin-bottom: 8px;
            }
        """)
        result_layout.addWidget(self.status_label)
        
        # 创建结果显示区域
        self.result_edit = QTextEdit()
        self.result_edit.setPlaceholderText("AI生成的创意建议将显示在这里...")
        self.result_edit.setMinimumHeight(150)
        self.result_edit.setReadOnly(True)
        self.result_edit.setStyleSheet("""
            QTextEdit {
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                padding: 15px;
                font-size: 14px;
                background-color: #F8F9FA;
                line-height: 1.5;
            }
        """)
        result_layout.addWidget(self.result_edit)
        
        # 创建重新生成按钮
        regenerate_layout = QHBoxLayout()
        regenerate_layout.addStretch()
        
        self.regenerate_button = QPushButton("🔄 重新生成")
        self.regenerate_button.setStyleSheet("""
            QPushButton {
                background-color: #607D8B;
                color: white;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #546E7A;
            }
            QPushButton:pressed {
                background-color: #455A64;
            }
            QPushButton:disabled {
                background-color: #B0BEC5;
                color: #E0E0E0;
            }
        """)
        self.regenerate_button.clicked.connect(self.regenerate_creative_idea)
        self.regenerate_button.setEnabled(False)  # 初始禁用
        regenerate_layout.addWidget(self.regenerate_button)
        
        result_layout.addLayout(regenerate_layout)
        result_group.setLayout(result_layout)
        main_layout.addWidget(result_group)
        
        # 创建按钮组
        button_box = QDialogButtonBox()
        
        # 创建取消按钮（左侧）
        cancel_button = button_box.addButton("取消", QDialogButtonBox.ButtonRole.RejectRole)
        cancel_button.clicked.connect(self.reject)
        
        # 创建确定按钮（右侧）
        self.ok_button = button_box.addButton("确定", QDialogButtonBox.ButtonRole.AcceptRole)
        self.ok_button.clicked.connect(self.accept_prompt)
        self.ok_button.setEnabled(False)  # 初始禁用，等有生成结果后启用
        
        main_layout.addWidget(button_box)
        
        # 设置布局
        self.setLayout(main_layout)
        
        # 设置窗口样式
        self.setStyleSheet("""
            QDialog {
                background-color: white;
            }
            QGroupBox {
                font-weight: bold;
                font-size: 14px;
                color: #424242;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 8px 0 8px;
            }
        """)
    
    def generate_creative_idea(self):
        """生成创意建议"""
        user_input = self.user_input_edit.toPlainText().strip()
        
        if not user_input:
            self.status_label.setText("请输入您的需求描述")
            self.status_label.setStyleSheet("""
                QLabel {
                    font-size: 12px;
                    color: #f44336;
                    font-style: italic;
                    margin-bottom: 8px;
                }
            """)
            return
        
        # 更新状态
        self.status_label.setText("正在生成创意建议，请稍候...")
        self.status_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                color: #2196F3;
                font-style: italic;
                margin-bottom: 8px;
            }
        """)
        
        # 禁用按钮
        self.generate_button.setEnabled(False)
        self.regenerate_button.setEnabled(False)
        self.ok_button.setEnabled(False)
        
        try:
            # 调用AI助手生成创意建议
            if self.ai_assistant:
                creative_prompt = self.ai_assistant.generate_creative_ideas(user_input, 1)
                if creative_prompt and len(creative_prompt) > 0:
                    self.current_prompt = creative_prompt[0]
                    self.result_edit.setPlainText(self.current_prompt)
                    
                    # 更新状态
                    self.status_label.setText("创意建议生成完成！")
                    self.status_label.setStyleSheet("""
                        QLabel {
                            font-size: 12px;
                            color: #4CAF50;
                            font-style: italic;
                            margin-bottom: 8px;
                        }
                    """)
                    
                    # 启用按钮
                    self.regenerate_button.setEnabled(True)
                    self.ok_button.setEnabled(True)
                else:
                    self.status_label.setText("生成失败，请检查API配置")
                    self.status_label.setStyleSheet("""
                        QLabel {
                            font-size: 12px;
                            color: #f44336;
                            font-style: italic;
                            margin-bottom: 8px;
                        }
                    """)
            else:
                self.status_label.setText("AI助手未初始化")
                self.status_label.setStyleSheet("""
                    QLabel {
                        font-size: 12px;
                        color: #f44336;
                        font-style: italic;
                        margin-bottom: 8px;
                    }
                """)
        except Exception as e:
            self.status_label.setText(f"生成出错: {str(e)}")
            self.status_label.setStyleSheet("""
                QLabel {
                    font-size: 12px;
                    color: #f44336;
                    font-style: italic;
                    margin-bottom: 8px;
                }
            """)
        finally:
            # 恢复生成按钮
            self.generate_button.setEnabled(True)
    
    def regenerate_creative_idea(self):
        """重新生成创意建议"""
        # 清空当前结果
        self.result_edit.clear()
        self.current_prompt = ""
        
        # 更新状态
        self.status_label.setText("正在重新生成创意建议...")
        self.status_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                color: #2196F3;
                font-style: italic;
                margin-bottom: 8px;
            }
        """)
        
        # 禁用按钮
        self.regenerate_button.setEnabled(False)
        self.ok_button.setEnabled(False)
        
        # 调用生成方法
        self.generate_creative_idea()
    
    def accept_prompt(self):
        """接受生成的提示词"""
        if self.current_prompt:
            # 发送信号
            self.prompt_generated.emit(self.current_prompt)
            # 关闭对话框
            self.accept()
        else:
            self.status_label.setText("请先生成创意建议")
            self.status_label.setStyleSheet("""
                QLabel {
                    font-size: 12px;
                    color: #f44336;
                    font-style: italic;
                    margin-bottom: 8px;
                }
            """)
