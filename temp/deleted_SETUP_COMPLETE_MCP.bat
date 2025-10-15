@echo off
echo ================================================
echo    Claude Desktop MCP 완전 설정 마스터 스크립트
echo ================================================
echo.

echo 🎯 이 스크립트는 다음 작업을 순서대로 수행합니다:
echo.
echo 1️⃣ Claude Desktop MCP 설정 파일 적용
echo 2️⃣ PostgreSQL purchase_db 데이터베이스 생성
echo 3️⃣ 설정 검증 및 완료 확인
echo.

pause

echo.
echo ================================================
echo    1단계: Claude Desktop MCP 설정 적용
echo ================================================
echo.

call "D:\구매대행분석\apply_claude_config.bat"

if errorlevel 1 (
    echo ❌ Claude Desktop 설정 적용 실패
    pause
    exit /b 1
)

echo.
echo ================================================
echo    2단계: PostgreSQL 데이터베이스 생성
echo ================================================
echo.

call "D:\구매대행분석\create_purchase_db.bat"

if errorlevel 1 (
    echo ❌ PostgreSQL 데이터베이스 생성 실패
    pause
    exit /b 1
)

echo.
echo ================================================
echo    3단계: 설정 완료 및 안내
echo ================================================
echo.

echo ✅ 모든 설정이 완료되었습니다!
echo.
echo 🎯 이제 해야 할 일:
echo.
echo 1. Claude Desktop을 완전히 종료하세요
echo    - 트레이 아이콘까지 모두 종료
echo    - 작업 관리자에서 Claude 프로세스 확인
echo.
echo 2. Claude Desktop을 다시 시작하세요
echo.
echo 3. 다음 명령으로 MCP 작동을 테스트하세요:
echo    - "현재 디렉토리 파일 목록 보여줘" (Desktop Commander)
echo    - "PostgreSQL 연결 상태 확인해줘" (PostgreSQL MCP)
echo    - "이 프로젝트 정보를 기억해줘" (Memory MCP)
echo.
echo 🔧 설정된 MCP 목록:
echo    ✅ Desktop Commander (@wonderwhy-er/desktop-commander)
echo    ✅ Sequential Thinking (@modelcontextprotocol/server-sequential-thinking)
echo    ✅ PostgreSQL Server (@modelcontextprotocol/server-postgres)
echo    ✅ GitHub Server (@modelcontextprotocol/server-github)
echo    ✅ Memory Server (@modelcontextprotocol/server-memory)
echo.
echo ⚠️  GitHub MCP 사용 시 실제 사용자명과 저장소명으로 수정하세요.
echo.
echo ================================================
echo ✅ 설정 완료! Claude Desktop을 재시작하세요.
echo ================================================
echo.
pause
