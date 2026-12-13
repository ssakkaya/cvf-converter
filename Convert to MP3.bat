@echo off
setlocal
chcp 65001 >nul
if "%~1"=="" goto hint
if "%~1"=="--clean" if "%~2"=="" goto hint

rem Same environment as in README.md and AGENTS.md. Set it up again when it is missing, broken or from another version.
set "VENV=%USERPROFILE%\.cvf-converter"
fc /b "%~dp0cvf2mp3.py" "%VENV%\Lib\site-packages\cvf2mp3.py" >nul 2>&1 && "%VENV%\Scripts\python.exe" -I -c "import imageio_ffmpeg" 2>nul || call :setup || goto end
"%VENV%\Scripts\cvf2mp3.exe" %*
goto end

:hint
echo Drop .cvf files or a folder onto this file to convert them to MP3.

:end
pause
exit /b

:setup
echo Setting up the converter. This happens once and needs an internet connection...
set "PY="
python -I -c "import sys; sys.exit(sys.version_info < (3, 10))" 2>nul && set "PY=python"
if not defined PY py -3 -I -c "import sys; sys.exit(sys.version_info < (3, 10))" 2>nul && set "PY=py -3"
if not defined PY echo Python 3.10 or newer was not found. Install it from https://www.python.org/downloads/ and try again.
if not defined PY exit /b 1
%PY% -I -m venv --clear "%VENV%" && "%VENV%\Scripts\python.exe" -I -m pip install --quiet --disable-pip-version-check "%~dp0." && exit /b 0
echo Setup failed. Check the internet connection and try again.
exit /b 1
