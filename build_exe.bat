@echo off
setlocal

cd /d "%~dp0"

python -m PyInstaller ^
  --clean ^
  --noconfirm ^
  --onefile ^
  --name ha_server_dos ^
  app.py

if errorlevel 1 (
  echo.
  echo Build failed.
  exit /b 1
)

echo.
echo Build successful.
echo EXE file: dist\ha_server_dos.exe
