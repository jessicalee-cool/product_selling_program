"""
Simple ChatGPT Automation using window title
"""
import time
import pyautogui
import pyperclip
import win32gui
import win32con

def find_and_activate_chatgpt():
    """Find ChatGPT by partial window title match"""
    def enum_callback(hwnd, result):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            # ChatGPT 창은 대화 내용이 제목에 표시됨
            if title and ('ChatGPT' in title or 'chat' in title.lower() or '?' in title or '!' in title):
                result.append((hwnd, title))
        return True
    
    windows = []
    win32gui.EnumWindows(enum_callback, windows)
    
    # Print all found windows
    print("Found windows:")
    for hwnd, title in windows:
        if len(title) > 0 and len(title) < 100:  # Reasonable title length
            print(f"  - {title}")
    
    # Look for likely ChatGPT window
    for hwnd, title in windows:
        # ChatGPT often shows the last message as title
        if any(keyword in title.lower() for keyword in ['hello', 'what', 'test', '?', 'chatgpt', 'calculate']):
            print(f"\nActivating window: {title}")
            win32gui.SetForegroundWindow(hwnd)
            time.sleep(0.5)
            return True
    
    return False

def send_and_get_response(message):
    """Send message and get response"""
    print(f"Sending: {message}")
    
    # Clear and type
    pyautogui.hotkey('ctrl', 'a')
    time.sleep(0.2)
    pyperclip.copy(message)
    time.sleep(0.2)
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(0.3)
    
    # Send
    pyautogui.press('enter')
    print("Message sent, waiting for response...")
    
    # Wait for response
    time.sleep(8)
    
    # Select all and copy
    pyautogui.hotkey('ctrl', 'a')
    time.sleep(0.3)
    pyautogui.hotkey('ctrl', 'c')
    time.sleep(0.3)
    
    # Get response
    response = pyperclip.paste()
    
    # Extract response after our message
    if message in response:
        parts = response.split(message)
        if len(parts) > 1:
            return parts[-1].strip()
    
    return response

if __name__ == "__main__":
    if find_and_activate_chatgpt():
        response = send_and_get_response("What is 7+7?")
        print(f"\nResponse: {response}")
    else:
        print("Could not find ChatGPT window")
