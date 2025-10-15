"""
ChatGPT OCR Test - 실제 테스트
"""
import time
import pyautogui
import pyperclip

print("=== ChatGPT OCR Test ===")
print("Testing basic functionality first...")

# 1. 기본 패키지 확인
try:
    import mss
    print("✓ mss installed")
except ImportError:
    print("✗ mss not installed - installing...")
    import subprocess
    subprocess.run(["pip", "install", "mss"], check=True)
    import mss

try:
    import pytesseract
    print("✓ pytesseract installed")
except ImportError:
    print("✗ pytesseract not installed - installing...")
    import subprocess
    subprocess.run(["pip", "install", "pytesseract"], check=True)
    import pytesseract

try:
    from PIL import Image
    print("✓ PIL installed")
except ImportError:
    print("✗ PIL not installed - installing...")
    import subprocess
    subprocess.run(["pip", "install", "Pillow"], check=True)
    from PIL import Image

# 2. 간단한 메시지 전송 테스트
def send_test_message():
    print("\n--- Sending test message to ChatGPT ---")
    print("Please make sure ChatGPT window is visible")
    print("Starting in 3 seconds...")
    
    for i in range(3, 0, -1):
        print(f"{i}...")
        time.sleep(1)
    
    # 화면 중앙 클릭 (ChatGPT 창이 있다고 가정)
    screen_width, screen_height = pyautogui.size()
    input_x = screen_width // 2
    input_y = screen_height - 200  # 하단 입력창 추정 위치
    
    print(f"Clicking at ({input_x}, {input_y})")
    pyautogui.click(x=input_x, y=input_y)
    time.sleep(0.5)
    
    # 메시지 입력
    message = "Hello ChatGPT! Please respond with: TEST SUCCESS"
    pyperclip.copy(message)
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(0.5)
    
    # 전송
    pyautogui.press('enter')
    print("Message sent!")
    
    return input_x, input_y

# 3. OCR 테스트
def test_ocr(x, y):
    print("\n--- Testing OCR ---")
    print("Waiting 5 seconds for response...")
    time.sleep(5)
    
    # 화면 캡처
    with mss.mss() as sct:
        # 응답 영역 추정 (입력창 위쪽)
        monitor = {
            "top": y - 400,
            "left": x - 400,
            "width": 800,
            "height": 300
        }
        
        print(f"Capturing region: {monitor}")
        screenshot = sct.grab(monitor)
        
        # 이미지로 변환
        img = Image.frombytes("RGB", screenshot.size, screenshot.rgb)
        
        # 디버깅용 저장
        img.save("test_capture.png")
        print("Screenshot saved as test_capture.png")
        
        # OCR 시도
        try:
            # Tesseract 경로 시도
            pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
            text = pytesseract.image_to_string(img)
            print("\n--- OCR Result ---")
            print(text)
        except Exception as e:
            print(f"OCR failed: {e}")
            print("Trying without Tesseract path...")
            try:
                text = pytesseract.image_to_string(img)
                print("\n--- OCR Result ---")
                print(text)
            except Exception as e2:
                print(f"OCR failed again: {e2}")
                print("\nTesseract might not be installed.")
                print("Download from: https://github.com/UB-Mannheim/tesseract/wiki")

# 실행
if __name__ == "__main__":
    x, y = send_test_message()
    test_ocr(x, y)
    print("\nTest complete! Check test_capture.png to see what was captured.")
