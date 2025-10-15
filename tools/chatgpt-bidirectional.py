# -*- coding: utf-8 -*-
"""
ChatGPT 양방향 통신 모듈
pywinauto를 사용한 안정적인 창 제어
"""

import subprocess
import time
import sys
import os

# UTF-8 인코딩 설정
os.environ['PYTHONIOENCODING'] = 'utf-8'

def install_pywinauto():
    """pywinauto 설치"""
    try:
        import pywinauto
        print("[OK] pywinauto already installed")
        return True
    except ImportError:
        print("[!] Installing pywinauto...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pywinauto", "pyperclip"])
        return True

def find_chatgpt_window():
    """ChatGPT 창 찾기"""
    try:
        from pywinauto import Application, Desktop
        
        # 방법 1: 프로세스 이름으로 찾기
        try:
            app = Application(backend="uia").connect(path="ChatGPT.exe")
            print("[OK] Found ChatGPT by process name")
            return app
        except:
            pass
            
        # 방법 2: 창 제목으로 찾기
        desktop = Desktop(backend="uia")
        windows = desktop.windows()
        
        for window in windows:
            try:
                title = window.window_text()
                if "ChatGPT" in title or "GPT" in title:
                    print(f"[OK] Found window: {title}")
                    app = Application(backend="uia").connect(handle=window.handle)
                    return app
            except:
                continue
                
        print("[X] ChatGPT window not found")
        return None
        
    except Exception as e:
        print(f"[X] Error: {e}")
        return None

def send_message_to_gpt(message):
    """GPT에 메시지 전송"""
    try:
        import pyperclip
        from pywinauto.keyboard import send_keys
        
        app = find_chatgpt_window()
        if not app:
            return False
            
        # 메인 창 가져오기
        main_window = app.top_window()
        
        # 창 활성화
        main_window.set_focus()
        time.sleep(0.5)
        
        # 클립보드에 메시지 복사
        pyperclip.copy(message)
        
        # 입력 필드 찾기 시도
        try:
            # 텍스트 입력 컨트롤 찾기
            edit_controls = main_window.descendants(control_type="Edit")
            if edit_controls:
                edit_controls[-1].set_focus()  # 마지막 Edit 컨트롤이 보통 입력창
                time.sleep(0.2)
        except:
            # 실패시 Tab 키로 이동
            for _ in range(5):
                send_keys("{TAB}")
                time.sleep(0.1)
        
        # 붙여넣기
        send_keys("^a")  # 전체 선택
        time.sleep(0.1)
        send_keys("^v")  # 붙여넣기
        time.sleep(0.2)
        
        # 전송
        send_keys("{ENTER}")
        
        print(f"[OK] Message sent: {message[:50]}...")
        return True
        
    except Exception as e:
        print(f"[X] Send failed: {e}")
        return False

def get_gpt_response():
    """GPT 응답 가져오기"""
    try:
        from pywinauto import Application
        import pyperclip
        from pywinauto.keyboard import send_keys
        
        app = find_chatgpt_window()
        if not app:
            return None
            
        main_window = app.top_window()
        main_window.set_focus()
        time.sleep(0.5)
        
        # 전체 선택 후 복사
        send_keys("^a")
        time.sleep(0.2)
        send_keys("^c")
        time.sleep(0.5)
        
        # 클립보드에서 텍스트 가져오기
        text = pyperclip.paste()
        
        # 마지막 응답 추출 (간단한 휴리스틱)
        lines = text.split('\n')
        
        # GPT 응답 패턴 찾기
        for i in range(len(lines)-1, -1, -1):
            line = lines[i].strip()
            if line and not line.startswith('You:') and len(line) > 10:
                return line
                
        return None
        
    except Exception as e:
        print(f"[X] Get response failed: {e}")
        return None

# 테스트
if __name__ == "__main__":
    print("[ChatGPT Communication Module]")
    print("================================")
    
    # pywinauto 설치
    if not install_pywinauto():
        print("[X] Failed to install pywinauto")
        sys.exit(1)
    
    # 창 찾기 테스트
    print("\n[1] Finding ChatGPT window...")
    app = find_chatgpt_window()
    
    if app:
        print("\n[2] Sending test message...")
        test_msg = "Test message from Claude. Please reply 'OK' if you see this."
        
        if send_message_to_gpt(test_msg):
            print("\n[3] Waiting for response...")
            time.sleep(5)  # GPT 응답 대기
            
            response = get_gpt_response()
            if response:
                print(f"\n[OK] Got response: {response}")
            else:
                print("\n[!] No response detected")
        else:
            print("\n[X] Failed to send message")
    else:
        print("\n[X] ChatGPT not running. Please start ChatGPT desktop app.")
