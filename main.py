import os
import sys
import logging
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
from src.ui.main_window import MainWindow

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("app.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def setup_environment():
    """设置环境
    
    - 创建必要的目录
    - 检查配置文件
    """
    try:
        # 创建临时目录
        os.makedirs('temp', exist_ok=True)
        
        # 检查配置文件
        if not os.path.exists('config.yaml'):
            logger.warning("配置文件不存在，将创建默认配置")
        
        return True
    except Exception as e:
        logger.error(f"设置环境出错: {e}")
        return False

def main():
    """主函数"""
    # 设置环境
    if not setup_environment():
        return 1
    
    # 创建应用
    app = QApplication(sys.argv)
    # 从配置文件获取项目名称
    from src.utils.config_utils import ConfigManager
    config_manager = ConfigManager()
    config = config_manager.get_config()
    project_name = config.get('project', {}).get('name', 'AIPaint Banana')
    app.setApplicationName(project_name)
    
    # 设置应用图标
    icon_path = os.path.join('assets', 'icons', 'app_icon.png')
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))
    
    # 创建主窗口
    window = MainWindow()
    window.show()
    
    # 运行应用
    return app.exec()

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        logger.critical(f"应用崩溃: {e}", exc_info=True)
        sys.exit(1)
