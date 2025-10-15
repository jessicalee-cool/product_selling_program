@echo off
echo Starting ChatGPT in Debug Mode...
echo.

REM ChatGPT 경로 찾기
set "CHATGPT_PATH1=%LOCALAPPDATA%\Programs\ChatGPT\ChatGPT.exe"
set "CHATGPT_PATH2=%LOCALAPPDATA%\Programs\chatgpt-desktop\ChatGPT.exe"
set "CHATGPT_PATH3=C:\Program Files\ChatGPT\ChatGPT.exe"

if exist "%CHATGPT_PATH1%" (
    set "CHATGPT_EXE=%CHATGPT_PATH1%"
) else if exist "%CHATGPT_PATH2%" (
    set "CHATGPT_EXE=%CHATGPT_PATH2%"
) else if exist "%CHATGPT_PATH3%" (
    set "CHATGPT_EXE=%CHATGPT_PATH3%"
) else (
    echo ChatGPT.exe not found in common locations!
    echo Please edit this file and set the correct path.
    pause
    exit /b 1
)

echo Found ChatGPT at: %CHATGPT_EXE%
echo.
echo Starting with Chrome DevTools Protocol on port 9222...
echo.

"%CHATGPT_EXE%" --remote-debugging-port=9222

pause
