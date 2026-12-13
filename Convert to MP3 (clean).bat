@echo off
chcp 65001 >nul
python "%~dp0cvf2mp3.py" --clean %*
pause
