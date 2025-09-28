@echo off
setlocal enabledelayedexpansion

REM AI绘画应用 - 批处理更新器
REM 不依赖Python，使用Windows内置工具

echo AI绘画应用 - 更新器
echo ==================================================

if "%~1"=="" (
    echo [错误] 缺少下载URL参数
    exit /b 1
)

if "%~2"=="" (
    echo [错误] 缺少目标目录参数
    exit /b 1
)

set DOWNLOAD_URL=%~1
set TARGET_DIR=%~2

REM 检查目标目录
if not exist "%TARGET_DIR%" (
    echo [错误] 目标目录不存在: %TARGET_DIR%
    exit /b 1
)

echo [信息] 下载URL: %DOWNLOAD_URL%
echo [信息] 目标目录: %TARGET_DIR%

REM 创建临时目录
set TEMP_DIR=%TEMP%\ai_paint_update
if exist "%TEMP_DIR%" (
    rmdir /s /q "%TEMP_DIR%" 2>nul
)
mkdir "%TEMP_DIR%"

REM 下载更新包
echo [信息] 正在下载更新包...
set ZIP_FILE=%TEMP_DIR%\update.zip

REM 使用PowerShell下载文件
powershell -Command "$ProgressPreference = 'SilentlyContinue'; Invoke-WebRequest -Uri '%DOWNLOAD_URL%' -OutFile '%ZIP_FILE%'"

if not exist "%ZIP_FILE%" (
    echo [错误] 下载失败
    goto :cleanup
)

REM 检查文件大小
for %%F in ("%ZIP_FILE%") do set FILE_SIZE=%%~zF
echo [信息] 下载完成，文件大小: %FILE_SIZE% 字节

REM 解压更新包
echo [信息] 正在解压更新包...

REM 使用PowerShell解压
powershell -Command "Add-Type -AssemblyName System.IO.Compression.FileSystem; [System.IO.Compression.ZipFile]::ExtractToDirectory('%ZIP_FILE%', '%TARGET_DIR%')"

if %ERRORLEVEL% neq 0 (
    echo [错误] 解压失败
    goto :cleanup
)

echo [信息] 解压完成
echo [信息] 更新完成！请重启应用程序。

:cleanup
REM 清理临时文件
if exist "%TEMP_DIR%" (
    rmdir /s /q "%TEMP_DIR%" 2>nul
)

exit /b 0