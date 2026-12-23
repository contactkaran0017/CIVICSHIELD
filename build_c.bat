@echo off
cd /d "%~dp0"
where gcc >nul 2>nul
if errorlevel 1 (
  echo GCC not found. Install MinGW-w64 and add its bin folder to PATH.
  pause
  exit /b 1
)
gcc -O2 -shared -o c_engine\civic_engine.dll c_engine\civic_engine.c
if errorlevel 1 (
  echo Build failed.
  pause
  exit /b 1
)
echo CIVICSHIELD C engine compiled successfully.
pause
