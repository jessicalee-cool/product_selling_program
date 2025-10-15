"""
ChatGPT Desktop Automation using pywinauto
슈퍼에이전트 시스템 - GPT 자동 연결
"""

import time
import pyperclip
from pywinauto import Application, Desktop
from pywinauto.keyboard import send_keys

class ChatGPTDesktopAutomation:
    def __init__(self):
        self.app = None
        self.window = None
        
    def connect(self):
        """ChatGPT 데스크톱 앱 연결"""
        try:
            # 실행 중인 ChatGPT 찾기
            self.app = Application(backend="uia").connect(title_re=".*ChatGPT.*")
            self.window = self.app.window(title_re=".*ChatGPT.*")
            self.window.set_focus()
            print("[✓] ChatGPT Desktop connected")
            return True
        except:
            # ChatGPT 실행
            self.app = Application(backend="uia").start("chatgpt")
            time.sleep(3)
            self.window = self.app.window(title_re=".*ChatGPT.*")
            print("[✓] ChatGPT Desktop started")
            return True
            
    def send_message(self, message):
        """메시지 전송"""
        try:
            # 창 활성화
            self.window.set_focus()
            time.sleep(0.5)
            
            # 클립보드에 복사
            pyperclip.copy(message)
            
            # 입력 필드 찾기 및 붙여넣기
            send_keys("^v")  # Ctrl+V
            time.sleep(0.2)
            send_keys("{ENTER}")
            
            print(f"[✓] Message sent: {message[:50]}...")
            return True
        except Exception as e:
            print(f"[✗] Error: {e}")
            return False
            
    def get_last_response(self):
        """마지막 응답 가져오기"""
        try:
            # 모든 텍스트 선택 및 복사
            send_keys("^a")  # Ctrl+A
            time.sleep(0.2)
            send_keys("^c")  # Ctrl+C
            time.sleep(0.5)
            
            # 클립보드에서 텍스트 가져오기
            text = pyperclip.paste()
            
            # 마지막 AI 응답 추출
            lines = text.split('\n')
            # ChatGPT 응답 패턴 찾기
            for i in range(len(lines)-1, -1, -1):
                if lines[i].strip() and not lines[i].startswith('You:'):
                    return lines[i]
            return None
        except Exception as e:
            print(f"[✗] Error getting response: {e}")
            return None

# 테스트
if __name__ == "__main__":
    gpt = ChatGPTDesktopAutomation()
    if gpt.connect():
        gpt.send_message("슈퍼에이전트 시스템 테스트입니다. 연결 확인!")
