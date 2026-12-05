@echo off
setlocal
cd /d "%~dp0"
call mvnw.cmd test
set "TEST_EXIT=%ERRORLEVEL%"
echo.
pause
exit /b %TEST_EXIT%
