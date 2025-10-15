"""
ChatGPT Web Bridge - Playwright를 사용한 웹 자동화
슈퍼에이전트 시스템의 ChatGPT 연동 모듈
"""

from playwright.sync_api import sync_playwright
import json
import time

class ChatGPTWebBridge:
    def __init__(self):
        self.playwright = sync_playwright().start()
        self.browser = None
        self.page = None
        
    def connect(self):
        """ChatGPT 웹에 연결"""
        self.browser = self.playwright.chromium.launch(headless=False)
        self.page = self.browser.new_page()
        self.page.goto("https://chatgpt.com")
        print("[ChatGPT Bridge] Connected to ChatGPT web")
        
    def send_message(self, message):
        """메시지 전송"""
        try:
            # 텍스트박스 찾기
            textbox = self.page.locator('textarea[placeholder*="무엇"]')
            textbox.fill(message)
            
            # Enter 키로 전송
            textbox.press("Enter")
            print(f"[ChatGPT Bridge] Message sent: {message[:50]}...")
            return True
        except Exception as e:
            print(f"[ChatGPT Bridge] Error: {e}")
            return False
            
    def get_response(self, timeout=30):
        """응답 받기"""
        try:
            # 응답 대기
            time.sleep(3)  # 응답 시작 대기
            
            # 마지막 메시지 가져오기
            messages = self.page.locator('[data-message-author-role="assistant"]')
            if messages.count() > 0:
                last_message = messages.last.text_content()
                return last_message
        except Exception as e:
            print(f"[ChatGPT Bridge] Error getting response: {e}")
            return None
            
    def close(self):
        """연결 종료"""
        if self.browser:
            self.browser.close()
        self.playwright.stop()

# MCP 서버로 래핑
if __name__ == "__main__":
    bridge = ChatGPTWebBridge()
    bridge.connect()
    
    # 테스트
    bridge.send_message("안녕하세요! 슈퍼에이전트 시스템 테스트입니다.")
    response = bridge.get_response()
    print(f"Response: {response}")
