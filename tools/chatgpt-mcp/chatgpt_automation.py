"""
ChatGPT Desktop Automation - Complete Two-way Communication
자동화, 속도, 토큰 절약(Plus 구독), 실시간 통신
"""

import time
import pyautogui
import pyperclip
import psutil
import win32gui
import win32con
import win32api
from typing import Optional, Tuple
import json
import sys
import logging

# 로깅 설정
logging.basicConfig(
    level=logging.DEBUG,
    filename='chatgpt_automation.log',
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class ChatGPTAutomation:
    def __init__(self):
        self.window_handle = None
        self.last_message = ""
        self.response_wait_time = 5  # 기본 응답 대기 시간
        
        # PyAutoGUI 설정
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.1
        
    def find_chatgpt_window(self) -> bool:
        """ChatGPT 창 찾기"""
        # 먼저 프로세스 찾기
        for proc in psutil.process_iter(['pid', 'name']):
            if proc.info['name'] == 'ChatGPT.exe':
                pid = proc.info['pid']
                
                # 해당 PID의 창 찾기
                def enum_windows_callback(hwnd, target_pid):
                    try:
                        _, window_pid = win32api.GetWindowThreadProcessId(hwnd)
                        if window_pid == target_pid and win32gui.IsWindowVisible(hwnd):
                            self.window_handle = hwnd
                            return False  # 찾았으면 중단
                    except:
                        pass
                    return True
                
                win32gui.EnumWindows(enum_windows_callback, pid)
                
                if self.window_handle:
                    logging.info(f"Found ChatGPT window: {self.window_handle}")
                    return True
        
        return False
    
    def activate_window(self) -> bool:
        """ChatGPT 창 활성화"""
        if not self.window_handle and not self.find_chatgpt_window():
            return False
        
        try:
            # 창 복원 및 활성화
            win32gui.ShowWindow(self.window_handle, win32con.SW_RESTORE)
            win32gui.SetForegroundWindow(self.window_handle)
            time.sleep(0.5)
            return True
        except Exception as e:
            logging.error(f"Window activation failed: {e}")
            return False
    
    def send_message(self, message: str) -> bool:
        """메시지 전송"""
        try:
            if not self.activate_window():
                return False
            
            self.last_message = message
            
            # 입력 필드 클리어
            pyautogui.hotkey('ctrl', 'a')
            time.sleep(0.1)
            pyautogui.press('delete')
            time.sleep(0.1)
            
            # 클립보드로 텍스트 입력
            pyperclip.copy(message)
            time.sleep(0.1)
            pyautogui.hotkey('ctrl', 'v')
            time.sleep(0.2)
            
            # 엔터로 전송
            pyautogui.press('enter')
            time.sleep(0.5)
            
            logging.info(f"Message sent: {message}")
            return True
            
        except Exception as e:
            logging.error(f"Send message failed: {e}")
            return False
    
    def capture_response(self, max_wait: int = 10) -> str:
        """응답 캡처 - 더 정확한 방법"""
        try:
            if not self.activate_window():
                return "ERROR: Window not found"
            
            # 이전 클립보드 내용 저장
            prev_clipboard = pyperclip.paste()
            
            # 응답 대기 (타이핑 애니메이션 고려)
            time.sleep(3)
            
            # 여러 번 시도
            for attempt in range(max_wait):
                time.sleep(1)
                
                # 전체 선택 및 복사
                pyautogui.hotkey('ctrl', 'a')
                time.sleep(0.2)
                pyautogui.hotkey('ctrl', 'c')
                time.sleep(0.3)
                
                # 클립보드 내용 확인
                current_text = pyperclip.paste()
                
                # 새로운 내용이 있는지 확인
                if current_text and current_text != prev_clipboard:
                    # 마지막 메시지 이후 내용 추출
                    if self.last_message in current_text:
                        parts = current_text.split(self.last_message)
                        if len(parts) > 1:
                            response = parts[-1].strip()
                            
                            # 불필요한 UI 텍스트 제거
                            lines = response.split('\n')
                            clean_lines = []
                            
                            for line in lines:
                                line = line.strip()
                                if line and not any(skip in line for skip in 
                                    ['Copy', 'Share', 'Regenerate', '👍', '👎', '📋']):
                                    clean_lines.append(line)
                            
                            if clean_lines:
                                result = ' '.join(clean_lines)
                                logging.info(f"Response captured: {result[:100]}...")
                                return result
                
                # 응답이 아직 완성되지 않았을 수 있음
                if attempt < max_wait - 1:
                    time.sleep(1)
            
            return "No response captured"
            
        except Exception as e:
            logging.error(f"Capture response failed: {e}")
            return f"ERROR: {e}"
    
    def chat(self, message: str) -> str:
        """양방향 대화"""
        if not self.send_message(message):
            return "ERROR: Failed to send message"
        
        return self.capture_response()
    
    def test_connection(self) -> bool:
        """연결 테스트"""
        response = self.chat("Hi! Please respond with just 'OK' if you can hear me.")
        return "OK" in response or "ok" in response.lower()

# MCP 서버 통합
class ChatGPTMCPServer:
    def __init__(self):
        self.automation = ChatGPTAutomation()
        
    def handle_request(self, request):
        """MCP 요청 처리"""
        method = request.get("method")
        params = request.get("params", {})
        
        if method == "initialize":
            return {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {
                    "name": "chatgpt",
                    "version": "2.0.0"
                }
            }
        
        elif method == "tools/list":
            return {
                "tools": [
                    {
                        "name": "chat_with_gpt",
                        "description": "Send message to ChatGPT and get response",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "message": {
                                    "type": "string",
                                    "description": "Message to send"
                                }
                            },
                            "required": ["message"]
                        }
                    },
                    {
                        "name": "test_connection",
                        "description": "Test ChatGPT connection",
                        "inputSchema": {
                            "type": "object",
                            "properties": {}
                        }
                    }
                ]
            }
        
        elif method == "tools/call":
            tool_name = params.get("name")
            arguments = params.get("arguments", {})
            
            if tool_name == "chat_with_gpt":
                message = arguments.get("message", "")
                response = self.automation.chat(message)
                
                return {
                    "content": [
                        {
                            "type": "text",
                            "text": response
                        }
                    ]
                }
            
            elif tool_name == "test_connection":
                success = self.automation.test_connection()
                return {
                    "content": [
                        {
                            "type": "text",
                            "text": "Connection successful!" if success else "Connection failed"
                        }
                    ]
                }
        
        return {"error": {"code": -32601, "message": f"Unknown method: {method}"}}
    
    def run(self):
        """MCP 서버 실행"""
        logging.info("ChatGPT MCP Server started")
        print("ChatGPT MCP Server ready", file=sys.stderr)
        
        while True:
            try:
                line = sys.stdin.readline()
                if not line:
                    break
                
                request = json.loads(line.strip())
                result = self.handle_request(request)
                
                response = {
                    "jsonrpc": "2.0",
                    "id": request.get("id")
                }
                
                if "error" in result:
                    response["error"] = result["error"]
                else:
                    response["result"] = result
                
                print(json.dumps(response))
                sys.stdout.flush()
                
            except Exception as e:
                logging.error(f"Server error: {e}")

if __name__ == "__main__":
    # 직접 테스트
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        automation = ChatGPTAutomation()
        if automation.find_chatgpt_window():
            print("ChatGPT window found!")
            response = automation.chat("What is 3+3?")
            print(f"Response: {response}")
        else:
            print("ChatGPT window not found!")
    else:
        # MCP 서버 모드
        server = ChatGPTMCPServer()
        server.run()
