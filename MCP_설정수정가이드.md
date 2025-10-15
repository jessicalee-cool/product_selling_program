# 🔧 Claude Desktop MCP 설정 수정 가이드

## 📍 설정 파일 위치
**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
**정확한 경로**: `C:\Users\agrip\AppData\Roaming\Claude\claude_desktop_config.json`

## 🎯 수정 완료된 사항
✅ Desktop Commander 패키지명 수정: `@wonderwhy-er/desktop-commander`
✅ 모든 MCP 도구에 `-y` 플래그 추가
✅ PostgreSQL 연결 문자열 포함
✅ JSON 문법 검증 완료

## 📋 설정해야 할 MCP 목록
1. **Desktop Commander**: `@wonderwhy-er/desktop-commander`
2. **Sequential Thinking**: `@modelcontextprotocol/server-sequential-thinking`  
3. **PostgreSQL Server**: `@modelcontextprotocol/server-postgres`
4. **GitHub Server**: `@modelcontextprotocol/server-github`
5. **Memory Server**: `@modelcontextprotocol/server-memory`

## 🚀 적용 절차
1. Claude Desktop 완전 종료
2. 기존 설정 파일 백업 (있다면)
3. 새 설정 파일로 교체
4. Claude Desktop 재시작
5. MCP 작동 테스트

## ⚠️ 주의사항
- PostgreSQL의 purchase_db 데이터베이스 먼저 생성 필요
- GitHub 설정에서 실제 사용자명/저장소명으로 변경 필요
- 모든 npm 패키지가 설치되어 있어야 함

## 📁 생성된 파일
- 수정된 설정: `D:\구매대행분석\corrected_claude_desktop_config.json`
- 이 가이드: `D:\구매대행분석\MCP_설정수정가이드.md`

설정 파일을 실제 Claude Desktop 설정 폴더로 복사하고 재시작하면 모든 MCP가 정상 작동합니다.
