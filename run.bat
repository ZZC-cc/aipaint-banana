@echo off
REM 切换到UTF-8代码页
chcp 65001 > nul
echo 正在启动AIPaint Banana...

REM 检查是否存在虚拟环境
if not exist venv (
    echo 创建Python虚拟环境...
    python -m venv venv
)

REM 激活虚拟环境
call venv\Scripts\activate

REM 检查依赖
echo 检查依赖...
pip install -r requirements.txt

REM 启动应用
echo 启动应用...
python main.py --config config_dev.yaml
@REM python main.py

REM 如果应用崩溃，保持窗口打开
if %ERRORLEVEL% NEQ 0 (
    echo 应用异常退出，错误代码: %ERRORLEVEL%
    echo 请查看app.log获取详细信息
    pause
)
