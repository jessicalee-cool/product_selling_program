#!/usr/bin/env python3
"""
ChatGPT Web Automation with Session Persistence
비용 절감을 위한 Plus 구독 활용
"""
import json
import os
from playwright.sync_api import sync_playwright
import time

class ChatGPTWeb:
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        self.auth_file = "chatgpt_auth.json"
        
    def setup(self):
        """브라우저 초기화 및 세션 로드"""
        playwright = sync_playwright().start()
        self.browser = playwright.chromium.launch(headless=False)
        
        # 저장된 세션이 있으면 로드
        if os.path.exists(self.auth_file):
            print("Loading saved session...")
            self.context = self.browser.new_context(storage_state=self.auth_file)
        else:
            print("Creating new session...")
            self.context = self.browser.new_context()
        
        self.page = self.context.new_page()
        
    def login(self):
        """수동 로그인 및 세션 저장"""
        self.page.goto("https://chat.openai.com")
        
        print("Please login manually in the browser window.")
        print("After login, press Enter here...")
        input()
        
        # 세션 저장
        self.context.storage_state(path=self.auth_file)
        print(f"Session saved to {self.auth_file}")
        
    def send_message(self, message):
        """메시지 전송 및 응답 받기"""
        try:
            # ChatGPT 페이지로 이동
            if self.page.url != "https://chat.openai.com/":
                self.page.goto("https://chat.openai.com")
                time.sleep(2)
            
            # 텍스트 입력 영역 찾기
            textarea = self.page.locator("textarea").first
            textarea.fill(message)
            
            # Enter 키로 전송
            textarea.press("Enter")
            
            # 응답 대기 (스트리밍 완료까지)
            time.sleep(3)
            
            # 마지막 응답 가져오기
            response_elements = self.page.locator("[data-message-author-role='assistant']").all()
            if response_elements:
                last_response = response_elements[-1].text_content()
                return last_response
            
            return "No response received"
            
        except Exception as e:
            return f"Error: {str(e)}"
    
    def close(self):
        """브라우저 종료"""
        if self.browser:
            self.browser.close()

# MCP 서버 통합
def create_mcp_server():
    """MCP 서버 코드"""
    import sys
    
    bot = ChatGPTWeb()
    bot.setup()
    
    # 로그인 확인
    bot.page.goto("https://chat.openai.com")
    time.sleep(2)
    
    if "log in" in bot.page.content().lower():
        print("Login required. Starting login process...", file=sys.stderr)
        bot.login()
    
    print("ChatGPT Web MCP Server ready", file=sys.stderr)
    
    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break
            
            request = json.loads(line.strip())
            method = request.get("method")
            id_val = request.get("id")
            
            if method == "initialize":
                result = {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "chatgpt-web", "version": "1.0"}
                }
            
            elif method == "tools/list":
                result = {
                    "tools": [{
                        "name": "chat_with_gpt",
                        "description": "Chat with ChatGPT using web interface",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "message": {"type": "string"}
                            },
                            "required": ["message"]
                        }
                    }]
                }
            
            elif method in ["resources/list", "prompts/list"]:
                result = {method.split("/")[0]: []}
            
            elif method == "tools/call":
                params = request.get("params", {})
                if params.get("name") == "chat_with_gpt":
                    message = params.get("arguments", {}).get("message", "")
                    response = bot.send_message(message)
                    result = {"content": [{"type": "text", "text": response}]}
                else:
                    result = {"error": {"code": -32601, "message": "Unknown tool"}}
            
            else:
                if not method.startswith("notifications/"):
                    result = {"error": {"code": -32601, "message": f"Unknown method: {method}"}}
                else:
                    continue
            
            response = {"jsonrpc": "2.0", "id": id_val}
            if "error" in result:
                response["error"] = result["error"]
            else:
                response["result"] = result
            
            print(json.dumps(response), flush=True)
            
        except Exception as e:
            print(json.dumps({
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32603, "message": str(e)}
            }), flush=True)

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        # 테스트 모드
        print("Testing ChatGPT Web Automation...")
        bot = ChatGPTWeb()
        bot.setup()
        
        bot.page.goto("https://chat.openai.com")
        time.sleep(2)
        
        if "log in" in bot.page.content().lower():
            bot.login()
        
        response = bot.send_message("What is 10+10?")
        print(f"Response: {response}")
        
        bot.close()
    else:
        # MCP 서버 모드
        create_mcp_server()
