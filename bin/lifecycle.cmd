@echo off
rem The kit's one command for cmd and PowerShell: runs tools/lifecycle with Python 3.11+.
rem cmd looks for a bare name in the current folder before PATH, and that folder can be a
rem checkout holding a python.bat of its own: this variable, by being set, stops it.
setlocal
set "NoDefaultCurrentDirectoryInExePath=1"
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
if "%~1 %~2"=="hook agy-pre-command" goto :agy_deny
if "%~1 %~2"=="hook agy-session-start" goto :agy_empty
if "%~1 %~2"=="hook pre-bash" goto :claude_guard
exit /b 127

:agy_deny
echo {"decision": "deny", "reason": "BLOCKED for the reviewer: needs Python 3.11 or later on PATH"}
exit /b 0

:agy_empty
echo {}
exit /b 0

:claude_guard
findstr /r "\"agent_type\"[ 	]*:[ 	]*\"lifecycle:reviewer\"" >nul 2>&1
if not errorlevel 1 exit /b 2
exit /b 127
