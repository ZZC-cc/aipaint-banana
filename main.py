import os
import sys
import logging
import ctypes
import subprocess
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
from src.ui.main_window import MainWindow


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False


def run_as_admin():
    """以管理员身份重启程序"""
    import os
    if getattr(sys, 'frozen', False):
        # 打包模式
        params = ' '.join(sys.argv[1:])
        work_dir = os.path.dirname(sys.executable)
    else:
        # 开发模式
        script_path = os.path.abspath(__file__)
        # 正确传递参数：脚本路径和参数分开
        params = f'\"{script_path}\" ' + ' '.join(sys.argv[1:])
        work_dir = os.path.dirname(script_path)
    ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, work_dir, 1)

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

import argparse


def main():
    """主函数"""
    # 解析命令行参数
    parser = argparse.ArgumentParser(description='AI绘画工具')
    parser.add_argument('--config', default='config.yaml', help='配置文件路径，默认config.yaml')
    args = parser.parse_args()
    
    # 设置环境
    if not setup_environment():
        return 1
    
    # 创建应用
    app = QApplication(sys.argv)
    
    # 检测配置文件类型并选择合适的配置管理器
    config_path = args.config
    
    # 检查是否存在加密配置文件
    encrypted_config_path = config_path.replace('.yaml', '.enc') if config_path.endswith('.yaml') else config_path + '.enc'
    
    if os.path.exists(encrypted_config_path):
        # 使用加密配置管理器
        from src.utils.encrypted_config import ConfigManager
        print(f"🔒 使用加密配置文件: {encrypted_config_path}")
        config_manager = ConfigManager(config_path=encrypted_config_path)
    else:
        # 使用普通配置管理器
        from src.utils.config_utils import ConfigManager
        print(f"📄 使用明文配置文件: {config_path}")
        config_manager = ConfigManager(config_path=config_path)
    
    config = config_manager.get_config()
    
    # 调试信息：显示加载的配置文件路径和项目信息
    print(f"✅ 配置文件路径: {config_manager.config_path}")
    print(f"✅ 项目名称: {config.get('project', {}).get('name', '未找到')}")
    print(f"✅ 项目版本: {config.get('project', {}).get('version', '未找到')}")
    
    project_name = config.get('project', {}).get('name', 'AIPaint Banana')
    app.setApplicationName(project_name)
    
    # 使用正确的配置文件路径初始化数据库管理器
    from src.utils.db_utils import DatabaseManager
    DatabaseManager._instance = None  # 重置单例实例，确保使用新的配置
    db_manager = DatabaseManager.get_instance(config_path=args.config)
    
    # 使用正确的配置文件路径初始化用户管理器
    from src.core.user_manager import UserManager
    UserManager._instance = None  # 重置单例实例，确保使用新的配置
    user_manager = UserManager.get_instance(config_path=args.config)
    
    # 打印存储桶和数据库名信息
    print(f"✅ 存储桶名称: {config.get('storage', {}).get('tos', {}).get('bucket_name', '未找到')}")
    print(f"✅ 数据库名称: {config.get('database', {}).get('mysql', {}).get('database', '未找到')}")
    
    # 同步提示词从数据库到文件
    try:
        from src.utils.prompts_sync import PromptsSync
        prompts_sync = PromptsSync()
        if prompts_sync.sync_prompts_from_database():
            print("✅ 提示词同步成功")
        else:
            print("⚠️ 提示词同步失败，使用默认提示词")
    except Exception as e:
        print(f"⚠️ 提示词同步异常: {str(e)}，使用默认提示词")
    
    # 设置应用图标
    icon_path = os.path.join('assets', 'icons', 'app_icon.png')
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))
    
    # 创建主窗口，传递配置文件路径
    window = MainWindow(config_path=args.config)
    window.show()
    
    # 运行应用
    return app.exec()

if __name__ == "__main__":
    # 检查管理员权限
    if not is_admin():
        logger.info("检测到非管理员模式，正在以管理员身份重启程序")
        run_as_admin()
        sys.exit(0)
    
    try:
        sys.exit(main())
    except Exception as e:
        logger.critical(f"应用崩溃: {e}", exc_info=True)
        sys.exit(1)
