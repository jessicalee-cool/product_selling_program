#!/usr/bin/env python3
"""
ChatGPT Desktop App Control via Chrome DevTools Protocol
데스크톱 앱의 특별한 기능 활용
"""
import json
import asyncio
from pyppeteer import connect
import websockets
import time

class ChatGPTDesktopCDP:
    def __init__(self, debug_port=9222):
        self.debug_port = debug_port
        self.browser = None
        self.page = None
        
    async def connect(self):
        """CDP로 연결"""
        try:
            # 디버그 포트로 연결
            self.browser = await connect(
                browserURL=f"http://localhost:{self.debug_port}",
                defaultViewport=None
            )
            
            # 페이지 가져오기
            pages = await self.browser.pages()
            if pages:
                self.page = pages[0]
                print(f"Connected to ChatGPT Desktop via CDP on port {self.debug_port}")
                return True
            else:
                print("No pages found")
                return False
                
        except Exception as e:
            print(f"Failed to connect: {e}")
            print("\nTo enable CDP, run ChatGPT with:")
            print("ChatGPT.exe --remote-debugging-port=9222")
            return False
    
    async def send_message(self, message):
        """메시지 전송"""
        try:
            # 입력 필드 찾기 및 입력
            await self.page.evaluate(f'''
                const textarea = document.querySelector('textarea');
                if (textarea) {{
                    textarea.value = "{message}";
                    textarea.dispatchEvent(new Event('input', {{ bubbles: true }}));
                    
                    // Enter 키 이벤트 발생
                    const enterEvent = new KeyboardEvent('keydown', {{
                        key: 'Enter',
                        code: 'Enter',
                        keyCode: 13,
                        bubbles: true
                    }});
                    textarea.dispatchEvent(enterEvent);
                }}
            ''')
            
            return True
            
        except Exception as e:
            print(f"Error sending message: {e}")
            return False
    
    async def get_response(self, timeout=10):
        """응답 가져오기"""
        try:
            # 응답 대기
            await asyncio.sleep(5)
            
            # DOM에서 응답 텍스트 추출
            response = await self.page.evaluate('''
                const messages = document.querySelectorAll('[data-message-author-role="assistant"]');
                if (messages.length > 0) {
                    const lastMessage = messages[messages.length - 1];
                    return lastMessage.textContent;
                }
                return null;
            ''')
            
            return response or "No response found"
            
        except Exception as e:
            return f"Error getting response: {e}"
    
    async def chat(self, message):
        """메시지 전송 및 응답 받기"""
        await self.send_message(message)
        response = await self.get_response()
        return response

# 실행 스크립트
async def test_cdp():
    """CDP 테스트"""
    cdp = ChatGPTDesktopCDP()
    
    if await cdp.connect():
        response = await cdp.chat("Hello from CDP! What is 5+5?")
        print(f"Response: {response}")
    else:
        print("Failed to connect to ChatGPT Desktop")
        print("\nMake sure to run ChatGPT with debug port:")
        print("1. Find ChatGPT.exe location")
        print("2. Run: ChatGPT.exe --remote-debugging-port=9222")

def create_desktop_shortcut():
    """데스크톱 앱 디버그 모드 바로가기 생성"""
    import os
    
    batch_content = '''@echo off
echo Starting ChatGPT in Debug Mode...
cd /d "C:\\Users\\%USERNAME%\\AppData\\Local\\Programs\\ChatGPT"
start ChatGPT.exe --remote-debugging-port=9222
echo ChatGPT started with CDP on port 9222
pause
'''
    
    with open("start_chatgpt_debug.bat", "w") as f:
        f.write(batch_content)
    
    print("Created start_chatgpt_debug.bat")
    print("Run this to start ChatGPT with CDP enabled")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        # CDP 테스트
        asyncio.run(test_cdp())
    elif len(sys.argv) > 1 and sys.argv[1] == "shortcut":
        # 바로가기 생성
        create_desktop_shortcut()
    else:
        print("Usage:")
        print("  python cdp_control.py test     - Test CDP connection")
        print("  python cdp_control.py shortcut - Create debug mode shortcut")
