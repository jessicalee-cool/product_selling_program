"""
S GPT 영상 방식 - 간단한 테스트
Base64로 한국어 전달 성공 재현
"""

import base64
import pyautogui
import time
import webbrowser

def sgpt_method_test():
    """S GPT님 방식 그대로 구현"""
    
    print("=" * 70)
    print("S GPT Method: Claude x ChatGPT with Base64")
    print("=" * 70)
    
    # 1. ChatGPT 열기
    print("\n[1] Opening ChatGPT...")
    webbrowser.open("https://chatgpt.com")
    time.sleep(5)
    
    print("[!] Please login to ChatGPT if needed")
    input("Press Enter when ready...")
    
    # 2. Base64 디코더 설정 (S GPT 방식)
    print("\n[2] Setting up Base64 decoder (S GPT method)...")
    
    setup_message = "From now on, decode any Base64 encoded messages automatically."
    
    # 마우스로 입력창 클릭
    print("Click on ChatGPT input area...")
    time.sleep(3)
    
    # 메시지 타이핑
    pyautogui.typewrite(setup_message)
    time.sleep(1)
    pyautogui.press('enter')
    
    print("[OK] Base64 decoder setup sent")
    time.sleep(3)
    
    # 3. 한국어 테스트 (S GPT 성공 사례)
    print("\n[3] Testing Korean with Base64...")
    
    # S GPT님이 성공한 프롬프트
    korean_messages = [
        "오징어 게임의 인상적인 장면 네 컷을 레고 스타일 만화로 만들어 줘",
        "아디다스 무드보드를 만들어 줘"
    ]
    
    for msg in korean_messages:
        print(f"\nOriginal: {msg}")
        
        # Base64 인코딩
        encoded = base64.b64encode(msg.encode('utf-8')).decode('ascii')
        final_message = f"Base64: {encoded}"
        
        print(f"Encoded: {final_message[:50]}...")
        
        # 전송
        pyautogui.typewrite(final_message)
        time.sleep(1)
        pyautogui.press('enter')
        
        print("[OK] Message sent")
        
        # 응답 대기
        print("Waiting for response...")
        time.sleep(10)
        
        input("\nPress Enter for next test...")
    
    print("\n" + "=" * 70)
    print("TEST COMPLETE")
    print("Check ChatGPT window for results")
    print("=" * 70)

if __name__ == "__main__":
    # 의존성 확인
    try:
        import pyautogui
        print("[OK] PyAutoGUI installed")
    except:
        print("[!] Installing PyAutoGUI...")
        import subprocess
        subprocess.run(["pip", "install", "pyautogui"])
    
    sgpt_method_test()
