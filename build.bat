@echo off
setlocal
set BASE=%~dp0

call "%BASE%venv\Scripts\activate.bat"

rem Set config file, default config.yaml, use config_dev.yaml if parameter is dev
if "%1"=="dev" (
    set CONFIG_FILE=config_dev.yaml
echo Using dev config: config_dev.yaml
) else (
    set CONFIG_FILE=config.yaml
    echo Using production config: config.yaml
)

rmdir /s /q "C:\AIDraw"
mkdir "C:\AIDraw"
mkdir "C:\AIDraw\resources"

"%BASE%venv\Scripts\pyinstaller.exe" --noconfirm --onefile --windowed --add-data "%BASE%resources;resources" --add-data "%BASE%%CONFIG_FILE%;." --add-data "%BASE%config;config" --add-data "%BASE%batch_updater.bat;." --icon "%BASE%resources\icon.png" --name "AIDraw" --clean --runtime-tmpdir "." --distpath "C:\AIDraw" --hidden-import PIL --hidden-import PIL._imagingtk --hidden-import PIL._tkinter_finder --hidden-import requests --hidden-import numpy --hidden-import yaml --hidden-import mysql.connector "%BASE%main.py"

if exist "%BASE%%CONFIG_FILE%" copy /Y "%BASE%%CONFIG_FILE%" "C:\AIDraw\config.yaml" >nul
if exist "%BASE%resources\icon.png" copy /Y "%BASE%resources\icon.png" "C:\AIDraw\resources\icon.png" >nul
if exist "%BASE%batch_updater.bat" copy /Y "%BASE%batch_updater.bat" "C:\AIDraw\batch_updater.bat" >nul
if exist "%BASE%simple_update.py" copy /Y "%BASE%simple_update.py" "C:\AIDraw\simple_update.py" >nul

rem Delete config.yaml file from build directory
if exist "C:\AIDraw\config.yaml" del /Q "C:\AIDraw\config.yaml"

echo Build done. Output: C:\AIDraw
echo Note: config.yaml has been removed from the build directory.
pause
