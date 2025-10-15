import pywinauto
from pywinauto.application import Application
import time
import pyperclip

class ChatGPTDesktopController:
    """ChatGPT Desktop 앱 완전 자동화 컨트롤러"""
    
    def __init__(self):
        self.app = None
        self.window = None
        self.connected = False
        
    def connect(self):
        """ChatGPT Desktop 앱에 연결"""
        try:
            # 실행 중인 ChatGPT 프로세스에 연결
            self.app = Application(backend="uia").connect(process=12592)
            self.window = self.app.window()
            
            print(f"[OK] ChatGPT Desktop connected")
            print(f"   Window Title: {self.window.window_text()}")
            
            # 모든 컨트롤 출력 (디버깅용)
            self.print_all_controls()
            
            self.connected = True
            return True
            
        except Exception as e:
            print(f"[ERROR] Connection failed: {e}")
            # ChatGPT 실행
            import subprocess
            subprocess.Popen([r"C:\Users\agrip\AppData\Local\Microsoft\WindowsApps\chatgpt.exe"])
            time.sleep(5)
            return self.connect()
    
    def print_all_controls(self):
        """모든 UI 컨트롤 출력 (구조 파악용)"""
        print("\n[INFO] UI Control Structure:")
        try:
            # 모든 자식 컨트롤 탐색
            for control in self.window.descendants():
                try:
                    control_type = control.element_info.control_type
                    name = control.element_info.name
                    if name:  # 이름이 있는 컨트롤만 출력
                        print(f"  [{control_type}] {name[:50]}...")
                except:
                    pass
        except Exception as e:
            print(f"  컨트롤 탐색 오류: {e}")
    
    def send_message(self, message):
        """메시지 전송"""
        try:
            # 윈도우 활성화
            self.window.set_focus()
            time.sleep(0.5)
            
            # 입력 필드 찾기 시도들
            input_methods = [
                # 방법 1: Edit 컨트롤 찾기
                lambda: self.window.child_window(control_type="Edit"),
                # 방법 2: 클래스 이름으로 찾기
                lambda: self.window.child_window(class_name_re=".*[Ee]dit.*"),
                # 방법 3: 텍스트 입력 가능한 컨트롤 찾기
                lambda: self.window.child_window(control_type="Document"),
            ]
            
            input_field = None
            for method in input_methods:
                try:
                    input_field = method()
                    if input_field.exists():
                        break
                except:
                    continue
            
            if input_field and input_field.exists():
                # 직접 입력
                input_field.set_focus()
                input_field.type_keys(message, with_spaces=True)
                time.sleep(0.5)
                input_field.type_keys("{ENTER}")
                print(f"[OK] Message sent (direct): {message[:50]}...")
                return True
            else:
                # 폴백: 클립보드 사용
                print("[WARN] Input field not found. Using clipboard")
                pyperclip.copy(message)
                time.sleep(0.2)
                
                # Ctrl+V로 붙여넣기
                self.window.type_keys("^v")
                time.sleep(0.5)
                self.window.type_keys("{ENTER}")
                
                print(f"[OK] Message sent (clipboard): {message[:50]}...")
                return True
                
        except Exception as e:
            print(f"[ERROR] Failed to send message: {e}")
            return False
    
    def get_last_response(self, wait_time=10):
        """마지막 응답 가져오기"""
        try:
            print(f"[WAIT] Waiting {wait_time} seconds for response...")
            time.sleep(wait_time)
            
            # 응답 영역 찾기
            response_methods = [
                # 방법 1: Document 타입
                lambda: self.window.child_window(control_type="Document"),
                # 방법 2: Text 타입
                lambda: self.window.child_window(control_type="Text"),
                # 방법 3: 특정 클래스
                lambda: self.window.child_window(class_name_re=".*[Tt]ext.*"),
            ]
            
            for method in response_methods:
                try:
                    response_area = method()
                    if response_area.exists():
                        text = response_area.window_text()
                        if text and len(text) > 10:
                            # 마지막 응답만 추출
                            lines = text.split('\n')
                            # ChatGPT 응답 찾기
                            for i in range(len(lines)-1, -1, -1):
                                if lines[i].strip() and not lines[i].startswith('You:'):
                                    print(f"[OK] Response received: {lines[i][:100]}...")
                                    return lines[i]
                except:
                    continue
            
            # 폴백: 전체 텍스트 가져오기
            all_text = self.window.window_text()
            print(f"[WARN] Full text: {all_text[:200]}...")
            return all_text
            
        except Exception as e:
            print(f"[ERROR] Failed to get response: {e}")
            return None
    
    def chat(self, message, wait_time=10):
        """대화 (전송 + 응답 수신)"""
        if not self.connected:
            self.connect()
        
        if self.send_message(message):
            return self.get_last_response(wait_time)
        return None

# 테스트
if __name__ == "__main__":
    controller = ChatGPTDesktopController()
    
    if controller.connect():
        print("\n[TEST] ChatGPT Desktop Bidirectional Communication Test")
        
        # 테스트 메시지
        response = controller.chat("Hello! What is 2+2?")
        
        if response:
            print(f"\n[RESPONSE] ChatGPT says:\n{response}")
        else:
            print("\n[ERROR] No response received")
