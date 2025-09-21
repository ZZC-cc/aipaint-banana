@echo off
call venv\Scripts\activate.bat
pyinstaller --noconfirm --onefile --windowed --add-data "resources;resources" --add-data "config.yaml;." --add-data "config;config" --name "AIDraw" --clean --runtime-tmpdir "." --distpath "C:\AIDraw" --hidden-import=PIL --hidden-import=PIL._imagingtk --hidden-import=PIL._tkinter_finder --hidden-import=requests --hidden-import=numpy --hidden-import=yaml --hidden-import=mysql.connector main.py
pause
