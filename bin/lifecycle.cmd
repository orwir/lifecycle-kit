@echo off
rem The kit's one command for cmd and PowerShell: runs tools/lifecycle with Python 3.11+.
where python >nul 2>&1
if errorlevel 1 goto :try_py
call python -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>&1
if errorlevel 1 goto :try_py
python "%~dp0..\tools\lifecycle" %*
exit /b %ERRORLEVEL%

:try_py
where py >nul 2>&1
if errorlevel 1 goto :missing
call py -3 -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>&1
if errorlevel 1 goto :missing
py -3 "%~dp0..\tools\lifecycle" %*
exit /b %ERRORLEVEL%

:missing
echo lifecycle: needs Python 3.11 or later on PATH 1>&2
if "%~1 %~2"=="hook pre-bash" goto :claude_guard
exit /b 127

:claude_guard
findstr /r "\"agent_type\"[ 	]*:[ 	]*\"lifecycle:reviewer\"" >nul 2>&1
if not errorlevel 1 exit /b 2
exit /b 127
