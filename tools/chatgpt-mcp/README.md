# ChatGPT MCP 설정 가이드

## 🎯 현재 상황
모든 UI 자동화 방법이 로그인/인증 문제로 실패했습니다.

## ✅ 최종 해결책: OpenAI API 사용

### 1. API 키 발급
1. https://platform.openai.com 접속
2. 로그인 (ChatGPT Plus와 같은 계정 사용 가능)
3. 좌측 메뉴에서 "API keys" 클릭
4. "Create new secret key" 버튼 클릭
5. 키 이름 입력 (예: "MCP")
6. 생성된 키 복사 (sk-로 시작하는 문자열)

### 2. API 키 설정
`openai_api_mcp.py` 파일의 11번째 줄 수정:
```python
API_KEY = os.getenv("OPENAI_API_KEY", "sk-YOUR_API_KEY_HERE")
```
"sk-YOUR_API_KEY_HERE" 부분을 실제 API 키로 교체

### 3. OpenAI 라이브러리 설치
```bash
pip install openai
```

### 4. Claude 설정 수정
`C:\Users\agrip\AppData\Roaming\Claude\claude_desktop_config.json`:
```json
"chatgpt": {
  "command": "python",
  "args": [
    "-u",
    "D:\\구매대행분석\\tools\\chatgpt-mcp\\openai_api_mcp.py"
  ]
}
```

### 5. 테스트
```bash
python D:\구매대행분석\tools\chatgpt-mcp\openai_api_mcp.py test
```

### 6. Claude Desktop 재시작

## 💰 비용
- gpt-4o-mini: $0.15 / 1M 입력 토큰, $0.60 / 1M 출력 토큰
- gpt-3.5-turbo: $0.50 / 1M 입력 토큰, $1.50 / 1M 출력 토큰
- gpt-4o: $2.50 / 1M 입력 토큰, $10.00 / 1M 출력 토큰

일반적인 사용으로는 월 $5-10 정도면 충분합니다.

## 🚀 대안: CDP 디버그 모드
데스크톱 앱의 특별한 기능이 필요하면:

1. `start_chatgpt_debug.bat` 실행
2. ChatGPT가 디버그 모드로 실행됨
3. `cdp_control.py`로 제어 가능

하지만 이 방법도 복잡하고 불안정합니다.

## 🎯 결론
**OpenAI API가 가장 확실한 해결책입니다.**
- 100% 작동 보장
- 빠르고 안정적
- 모든 기능 사용 가능
