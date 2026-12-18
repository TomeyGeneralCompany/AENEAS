@echo off
setlocal
set "SCRIPT_DIR=%~dp0"
if not defined AENEAS_DATA_DIR set "AENEAS_DATA_DIR=%LOCALAPPDATA%\AENEAS"
if not exist "%AENEAS_DATA_DIR%" mkdir "%AENEAS_DATA_DIR%"

if exist "%SCRIPT_DIR%AENEAS.exe" (
  start "" "%SCRIPT_DIR%AENEAS.exe" %*
  exit /b 0
)

set "ENTRY=%SCRIPT_DIR%aeneas_desktop.py"
if not exist "%ENTRY%" set "ENTRY=%SCRIPT_DIR%..\aeneas_desktop.py"
if not exist "%ENTRY%" (
  echo AENEAS error: could not locate aeneas_desktop.py
  exit /b 1
)

where pyw >nul 2>&1
if %ERRORLEVEL%==0 (
  start "" pyw -3 "%ENTRY%" --platform windows --data-dir "%AENEAS_DATA_DIR%" %*
  exit /b 0
)

where pythonw >nul 2>&1
if %ERRORLEVEL%==0 (
  start "" pythonw "%ENTRY%" --platform windows --data-dir "%AENEAS_DATA_DIR%" %*
  exit /b 0
)

python "%ENTRY%" --platform windows --data-dir "%AENEAS_DATA_DIR%" %*
