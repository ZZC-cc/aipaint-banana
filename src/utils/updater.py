import os
import sys
import shutil
import tempfile
import requests
import subprocess
import time

from .config_utils import ConfigManager
from .db_utils import DatabaseManager


def get_current_version() -> str:
    cfg = ConfigManager().get_config()
    return cfg.get('project', {}).get('version', '0.0.0')


def is_newer(latest: str, current: str) -> bool:
    def parse(v):
        return [int(x) if x.isdigit() else 0 for x in v.replace('-', '.').split('.')]
    a, b = parse(latest), parse(current)
    # 对齐长度
    n = max(len(a), len(b))
    a += [0] * (n - len(a))
    b += [0] * (n - len(b))
    return a > b


def fetch_latest_update():
    db = DatabaseManager.get_instance()
    return db.get_latest_update()


def download_file(url: str, dest_path: str):
    """下载文件，支持HTTP和本地文件URL"""
    if url.startswith('file:///'):
        # 处理本地文件URL
        file_path = url[8:].replace('/', os.sep)
        if os.path.exists(file_path):
            import shutil
            shutil.copy2(file_path, dest_path)
            return dest_path
        else:
            raise FileNotFoundError(f"本地文件不存在: {file_path}")
    else:
        # 处理HTTP URL
        with requests.get(url, stream=True, timeout=60) as r:
            r.raise_for_status()
            with open(dest_path, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
        return dest_path


def perform_self_update(download_url: str) -> bool:
    """下载新版本zip并解压覆盖当前程序目录（Windows, 兼容包含中文的路径）"""
    exe_dir = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(__file__)
    exe_log = os.path.join(exe_dir, 'update_info.txt')
    
    # 始终记录日志到txt文件
    def log_to_file(message):
        try:
            with open(exe_log, 'a', encoding='utf-8') as f:
                f.write(f"[{os.path.basename(exe_log)}] {message}\n")
        except Exception:
            pass
    
    log_to_file(f"更新检查开始 - 当前模式: {'打包' if getattr(sys, 'frozen', False) else '开发'}")
    
    if not getattr(sys, 'frozen', False):
        log_to_file("开发模式下跳过实际文件替换，仅模拟更新过程")
        # 模拟下载和解压日志
        try:
            tmp_dir = tempfile.mkdtemp(prefix='updater_')
            zip_path = os.path.join(tmp_dir, 'update.zip')
            download_file(download_url, zip_path)
            log_to_file(f"模拟下载完成: {zip_path} (大小: {os.path.getsize(zip_path)} 字节)")
            # 模拟解压
            with tempfile.TemporaryDirectory() as sim_dir:
                import zipfile
                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    zip_ref.extractall(sim_dir)
                log_to_file(f"模拟解压完成: 提取到临时目录 {sim_dir}, 文件数: {len(os.listdir(sim_dir))}")
            log_to_file("模拟更新成功，实际替换请在打包模式下测试")
            return True
        except Exception as e:
            log_to_file(f"模拟更新失败: {str(e)}")
            return False

    current_exe = sys.executable
    
    # 创建启动标记，便于用户确认已开始
    try:
        with open(os.path.join(exe_dir, 'update_started.txt'), 'w', encoding='utf-8') as f:
            f.write('update started')
    except Exception:
        log_to_file("创建启动标记失败")

    # 创建临时目录下载zip
    tmp_dir = tempfile.mkdtemp(prefix='updater_')
    zip_path = os.path.join(tmp_dir, 'update.zip')
    
    # 下载
    try:
        download_file(download_url, zip_path)
        log_to_file(f"下载完成: {zip_path} (大小: {os.path.getsize(zip_path)} 字节)")
    except Exception as e:
        log_to_file(f"下载失败: {str(e)}")
        print(f"下载失败: {e}")
        return False

    # 生成安全的备份目录
    backup_dir_path = os.path.join(exe_dir, f"backup_{time.strftime('%Y%m%d_%H%M%S')}")
    
    # 创建PowerShell更新脚本
    update_ps = os.path.join(tmp_dir, 'update.ps1')
    ps_script = f'''$ErrorActionPreference = "Stop"

$logPath = "{exe_log}"
$exeDir = "{exe_dir}"
$backupDir = "{backup_dir_path}"
$tmpDir = "{tmp_dir}"
$zipPath = "{zip_path}"
$currentExe = "{current_exe}"


function Write-Log {{
    param([string]$msg)
    Add-Content -Path $logPath -Value "[PowerShell] $msg" -Encoding UTF8
}}

Write-Log "更新开始时间: $(Get-Date)"

# 检查管理员权限 - 改为警告而不是错误
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")
if (-NOT $isAdmin) {{
    Write-Log "⚠️ 警告: 没有检测到管理员权限，某些操作可能会失败"
    Write-Log "如果更新失败，请右键点击程序，选择\"以管理员身份运行\"，然后再次尝试更新"
    # 继续执行，不再退出
}}

if ($isAdmin) {{
    Write-Log "✅ 具有管理员权限，继续更新"
}} else {{
    Write-Log "⚠️ 尝试在非管理员模式下继续更新"
}}

# 等待主程序退出
$processName = "AIDraw"
$maxWait = 30
$waited = 0
$proc = Get-Process -Name $processName -ErrorAction SilentlyContinue
while ($proc -and $waited -lt $maxWait) {{
    Write-Log "等待主程序退出... ($waited/$maxWait)"
    Start-Sleep -Seconds 1
    $waited++
    $proc = Get-Process -Name $processName -ErrorAction SilentlyContinue
}}
if ($proc) {{
    Write-Log "警告：主程序可能仍在运行，强制继续更新"
    # Stop-Process -Name $processName -Force  # 取消注释如果需要强制停止，但小心使用
}}
else {{
    Write-Log "主程序已退出"
}}

# 创建备份目录
if (!(Test-Path $backupDir)) {{
    New-Item -ItemType Directory -Path $backupDir | Out-Null
}}
Copy-Item -Path $exeDir -Destination $backupDir -Recurse -Force -ErrorAction SilentlyContinue
Write-Log "备份完成: $backupDir"

# 创建临时解压目录
$extractDir = Join-Path $tmpDir "extracted"
if (Test-Path $extractDir) {{
    Remove-Item $extractDir -Recurse -Force
}}

# 解压zip - 增强版本，提供多种解压方式
try {{
    Write-Log "尝试方法1: 使用Expand-Archive解压"
    Expand-Archive -Path $zipPath -DestinationPath $extractDir -Force
    Write-Log "PowerShell Expand-Archive解压成功"
}} catch {{
    Write-Log "Expand-Archive失败，尝试方法2: 使用.NET解压"
    try {{
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        [System.IO.Compression.ZipFile]::ExtractToDirectory($zipPath, $extractDir)
        Write-Log ".NET解压成功"
    }} catch {{
        Write-Log ".NET解压失败，尝试方法3: 使用Shell.Application"
        try {{
            $shell = New-Object -ComObject Shell.Application
            $zip = $shell.NameSpace($zipPath)
            $destination = $shell.NameSpace((Split-Path $extractDir))
            $destination.CopyHere($zip.Items(), 0x14)
            Write-Log "Shell.Application解压成功"
        }} catch {{
            Write-Log "Shell.Application解压失败，尝试方法4: 使用Python"
            try {{
                python -c "import zipfile; zipfile.ZipFile(r'$zipPath').extractall(r'$extractDir'); print('解压完成')" | Out-Null
                Write-Log "Python解压成功"
            }} catch {{
                Write-Log "所有解压方法均失败"
                exit 1
            }}
        }}
    }}
}}
Write-Log "文件解压成功到 $extractDir"

# 检查解压
if (!(Test-Path $extractDir)) {{
    Write-Log "解压目录为空或不存在"
    exit 1
}}

# 删除旧文件（保留配置文件）
$protectedFiles = @("config.yaml", "update_info.txt", "update_started.txt")
$protectedDirs = @("config", "temp")

# 尝试删除文件，捕获可能的错误
try {{
    Write-Log "开始删除旧文件..."
    Get-ChildItem -Path $exeDir -File | Where-Object {{ $_.Name -notin $protectedFiles }} | ForEach-Object {{
        try {{
            $_ | Remove-Item -Force -ErrorAction Stop
            Write-Log "已删除文件: $($_.Name)"
        }} catch {{
            Write-Log "无法删除文件: $($_.Name) - $($_.Exception.Message)"
        }}
    }}
    
    Get-ChildItem -Path $exeDir -Directory | Where-Object {{ $_.Name -notin $protectedDirs }} | ForEach-Object {{
        try {{
            $_ | Remove-Item -Recurse -Force -ErrorAction Stop
            Write-Log "已删除目录: $($_.Name)"
        }} catch {{
            Write-Log "无法删除目录: $($_.Name) - $($_.Exception.Message)"
        }}
    }}
    Write-Log "旧文件删除操作完成"
}} catch {{
    Write-Log "删除旧文件时出现错误: $_"
}}

# 复制新文件
try {{
    Write-Log "开始复制新文件..."
    $items = Get-ChildItem $extractDir
    foreach ($item in $items) {{
        try {{
            Write-Log "正在复制: $($item.Name)"
            Copy-Item -Path $item.FullName -Destination $exeDir -Recurse -Force -ErrorAction Stop
            Write-Log "成功复制: $($item.Name)"
        }} catch {{
            Write-Log "复制失败: $($item.Name) - $($_.Exception.Message)"
            # 尝试使用替代方法复制
            try {{
                Write-Log "尝试使用替代方法复制: $($item.Name)"
                if ($item.PSIsContainer) {{
                    # 如果是目录，创建目标目录
                    $destDir = Join-Path $exeDir $item.Name
                    if (!(Test-Path $destDir)) {{
                        New-Item -ItemType Directory -Path $destDir | Out-Null
                    }}
                    # 复制内容
                    Get-ChildItem -Path $item.FullName -Recurse | ForEach-Object {{
                        $targetPath = $_.FullName.Replace($extractDir, $exeDir)
                        if ($_.PSIsContainer) {{
                            if (!(Test-Path $targetPath)) {{
                                New-Item -ItemType Directory -Path $targetPath | Out-Null
                            }}
                        }} else {{
                            Copy-Item -Path $_.FullName -Destination $targetPath -Force -ErrorAction SilentlyContinue
                        }}
                    }}
                }} else {{
                    # 如果是文件，直接复制
                    $destFile = Join-Path $exeDir $item.Name
                    [System.IO.File]::Copy($item.FullName, $destFile, $true)
                }}
                Write-Log "替代方法复制成功: $($item.Name)"
            }} catch {{
                Write-Log "替代方法也失败: $($item.Name) - $($_.Exception.Message)"
            }}
        }}
    }}
    Write-Log "新文件复制操作完成"
}} catch {{
    Write-Log "复制新文件时出现错误: $_"
    exit 1
}}

# 清理临时文件
Remove-Item $extractDir -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item $tmpDir -Recurse -Force -ErrorAction SilentlyContinue
Write-Log "临时文件清理完成"

# 启动应用程序
Start-Process -FilePath $currentExe
Write-Log "新版本应用程序已启动"

Write-Log "更新成功完成！"
'''

    try:
        with open(update_ps, 'w', encoding='utf-8') as f:
            f.write(ps_script)
        log_to_file(f"PowerShell脚本创建成功: {update_ps}")
    except Exception as e:
        log_to_file(f"创建PowerShell脚本失败: {str(e)}")
        return False

    # 执行PowerShell脚本
    try:
        log_to_file("开始执行更新脚本...")
        proc = subprocess.Popen([
            'powershell.exe',
            '-ExecutionPolicy', 'Bypass',
            '-File', update_ps
        ], cwd=tmp_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8')
        return proc
    except Exception as e:
        log_to_file(f"执行更新脚本失败: {str(e)}")
        return None


def check_and_update() -> dict:
    """检查更新并（可选）执行更新。返回结果字典。"""
    try:
        latest = fetch_latest_update()
        if not latest:
            return {"updated": False, "reason": "no_update_info"}

        current = get_current_version()
        latest_ver = latest['version']
        if not is_newer(latest_ver, current):
            return {"updated": False, "reason": "already_latest", "version": current}

        # 有新版本，返回信息，由UI决定是否执行
        return {
            "updated": False,
            "has_update": True,
            "current": current,
            "latest": latest_ver,
            "changelog": latest.get('changelog') or '',
            "download_url": latest.get('download_url'),
            "mandatory": bool(latest.get('is_mandatory'))
        }
    except Exception as e:
        log_to_file(f"检查更新失败: {str(e)}")
        return {"updated": False, "reason": "check_failed", "error": str(e)}


