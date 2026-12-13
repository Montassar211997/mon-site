@echo off
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "runtime=C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1210-742-0_26.1210.742.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe"
if not exist "%runtime%" set "runtime=python"
"%runtime%" -c "import server" || goto missing

"%runtime%" wifi.py
pause
exit /b
:missing
echo Installer Python et les dependances selon README.md
pause

