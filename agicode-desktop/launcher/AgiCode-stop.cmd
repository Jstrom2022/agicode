@echo off
setlocal
set "AGICODE_DIR=%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$d=[IO.Path]::GetFullPath('%AGICODE_DIR%').TrimEnd('\'); Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'AgiCode-runtime.exe' -and $_.ExecutablePath -and ([IO.Path]::GetFullPath($_.ExecutablePath)).StartsWith($d+'\',[StringComparison]::OrdinalIgnoreCase) } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }; Write-Host 'AgiCode processes from this folder stopped.'"
endlocal
