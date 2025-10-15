@echo off
echo ================================================
echo    PostgreSQL 연결 정보 업데이트
echo ================================================
echo.

set /p PG_PASS="PostgreSQL 비밀번호 입력 (설치시 설정한 비밀번호): "

echo.
echo Claude Desktop 설정을 업데이트합니다...

(
echo {
echo   "mcpServers": {
echo     "desktop-commander": {
echo       "command": "npx",
echo       "args": ["desktop-commander"]
echo     },
echo     "postgres": {
echo       "command": "npx",
echo       "args": [
echo         "@modelcontextprotocol/server-postgres",
echo         "postgresql://postgres:%PG_PASS%@localhost:5432/purchase_db"
echo       ]
echo     },
echo     "github": {
echo       "command": "npx",
echo       "args": [
echo         "@modelcontextprotocol/server-github",
echo         "--owner", "your-username",
echo         "--repo", "purchase-analysis"
echo       ]
echo     }
echo   }
echo }
) > "%APPDATA%\Claude\claude_desktop_config.json"

echo.
echo ✓ 설정 완료!
echo.
echo Claude Desktop을 재시작해주세요.
pause