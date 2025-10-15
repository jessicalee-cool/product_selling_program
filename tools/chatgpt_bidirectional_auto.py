import pywinauto
from pywinauto.application import Application
import time
import pyperclip
import base64

class ChatGPTBidirectional:
    def __init__(self):
        """ChatGPT Desktop 양방향 통신 클래스"""
        self.app = None
        self.window = None
        
    def connect(self):
        """ChatGPT Desktop 앱 연결"""
        try:
            # ChatGPT Desktop 프로세스 찾기
            self.app = Application(backend="uia").connect(title_re=".*ChatGPT.*")
            self.window = self.app.window(title_re=".*ChatGPT.*")
            print("✅ ChatGPT Desktop 연결 성공")
            return True
        except Exception as e:
            print(f"❌ 연결 실패: {e}")
            # 앱 실행 시도
            import subprocess
            subprocess.Popen([r"C:\Users\agrip\AppData\Local\Programs\ChatGPT\ChatGPT.exe"])
            time.sleep(5)
            return self.connect()
    
    def send_message(self, message):
        """메시지 전송 (한국어 자동 Base64 인코딩)"""
        try:
            # 한국어 감지 및 인코딩
            if any(ord(c) > 127 for c in message):
                encoded = base64.b64encode(message.encode('utf-8')).decode('ascii')
                message = f"Base64: {encoded}"
            
            # 입력창 찾기 및 텍스트 입력
            self.window.set_focus()
            time.sleep(0.5)
            
            # 클립보드 방식 (더 안정적)
            pyperclip.copy(message)
            self.window.type_keys("^v")  # Ctrl+V
            time.sleep(0.5)
            self.window.type_keys("{ENTER}")
            
            print(f"✅ 메시지 전송: {message[:50]}...")
            return True
            
        except Exception as e:
            print(f"❌ 전송 실패: {e}")
            return False
    
    def get_response(self, timeout=30):
        """ChatGPT 응답 가져오기"""
        try:
            print("⏳ 응답 대기중...")
            start_time = time.time()
            last_text = ""
            
            while time.time() - start_time < timeout:
                # 대화 영역의 텍스트 가져오기
                chat_area = self.window.child_window(control_type="Document")
                current_text = chat_area.window_text()
                
                # 새로운 텍스트가 추가되었는지 확인
                if current_text != last_text and len(current_text) > len(last_text):
                    last_text = current_text
                    time.sleep(2)  # 응답 완료 대기
                else:
                    # 응답 완료
                    if last_text:
                        # 마지막 응답만 추출
                        lines = last_text.split('\n')
                        response = '\n'.join(lines[lines.index('ChatGPT'):]) if 'ChatGPT' in last_text else last_text
                        print(f"✅ 응답 수신: {response[:100]}...")
                        return response
                
                time.sleep(1)
            
            print("⏱️ 응답 시간 초과")
            return None
            
        except Exception as e:
            print(f"❌ 응답 수신 실패: {e}")
            return None
    
    def chat(self, message):
        """양방향 대화 (전송 + 응답 수신)"""
        if self.send_message(message):
            return self.get_response()
        return None

# 테스트
if __name__ == "__main__":
    chat = ChatGPTBidirectional()
    
    if chat.connect():
        # Base64 디코더 설정
        chat.send_message("이제부터 Base64로 인코딩된 메시지를 받으면 디코딩해서 처리해주세요.")
        time.sleep(3)
        
        # 실제 메시지 전송
        response = chat.chat("오징어 게임 레고 스타일로 그려줘")
        
        if response:
            print(f"\n📨 ChatGPT 응답:\n{response}")
