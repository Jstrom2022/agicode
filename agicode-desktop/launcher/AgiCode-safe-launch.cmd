@echo off
setlocal
cd /d "%~dp0"
if not exist "%~dp0AgiCode-runtime.exe" (
  echo AgiCode-runtime.exe not found. Extract the complete AgiCode archive first.
  pause
  exit /b 2
)
set "ELECTRON_RUN_AS_NODE="
set "NODE_OPTIONS="
set "AGICODE_PROFILE=%LOCALAPPDATA%\AgiCodeRebuild\desktop"
if not exist "%AGICODE_PROFILE%" mkdir "%AGICODE_PROFILE%" 2>nul
if not exist "%AGICODE_PROFILE%" set "AGICODE_PROFILE=%TEMP%\AgiCodeRebuild-desktop"
if not exist "%AGICODE_PROFILE%" mkdir "%AGICODE_PROFILE%" 2>nul
if not exist "%AGICODE_PROFILE%" set "AGICODE_PROFILE=%~dp0userdata"
if not exist "%AGICODE_PROFILE%" mkdir "%AGICODE_PROFILE%" 2>nul
set "AGICODE_HOME=%AGICODE_PROFILE%-home"
if not exist "%AGICODE_HOME%" mkdir "%AGICODE_HOME%" 2>nul
start "" "%~dp0AgiCode-runtime.exe" --no-sandbox --user-data-dir="%AGICODE_PROFILE%" %*
endlocal
