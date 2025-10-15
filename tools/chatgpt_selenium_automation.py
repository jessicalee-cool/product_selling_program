"""
ChatGPT Selenium Automation - 개선된 버전
ChromeDriver 자동 관리 포함
"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import json
import os

class ChatGPTBridge:
    def __init__(self):
        """초기화"""
        print("[Setup] Initializing ChatGPT Bridge...")
        
        # Chrome 옵션
        self.options = webdriver.ChromeOptions()
        self.options.add_argument("--disable-blink-features=AutomationControlled")
        self.options.add_experimental_option("excludeSwitches", ["enable-automation"])
        self.options.add_experimental_option('useAutomationExtension', False)
        
        # 사용자 프로필 (로그인 유지)
        user_data = os.path.expanduser("~\\AppData\\Local\\Google\\Chrome\\User Data\\ChatGPT")
        self.options.add_argument(f"user-data-dir={user_data}")
        
        # WebDriver 자동 설치 및 초기화
        print("[Setup] Installing/updating ChromeDriver...")
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=self.options)
        self.wait = WebDriverWait(self.driver, 30)
        
        print("[OK] ChatGPT Bridge initialized")
        
    def start(self):
        """ChatGPT 시작"""
        print("\n[1] Opening ChatGPT...")
        self.driver.get("https://chatgpt.com")
        time.sleep(3)
        
        # 로그인 확인
        try:
            self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "textarea")))
            print("[OK] ChatGPT ready")
            return True
        except:
            print("[!] Manual login required")
            print("    Please log in to ChatGPT in the opened browser")
            print("    Waiting up to 2 minutes...")
            
            try:
                self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "textarea")), 
                    timeout=120
                )
                print("[OK] Login successful")
                return True
            except:
                print("[X] Login timeout")
                return False
    
    def send_prompt(self, prompt):
        """프롬프트 전송"""
        try:
            # 텍스트 영역 찾기
            textarea = self.driver.find_element(By.CSS_SELECTOR, "textarea")
            
            # 기존 텍스트 지우기
            textarea.clear()
            time.sleep(0.5)
            
            # 새 프롬프트 입력
            textarea.send_keys(prompt)
            time.sleep(0.5)
            
            # 전송
            textarea.send_keys(Keys.RETURN)
            
            print(f"[->] Sent: {prompt[:80]}...")
            return True
            
        except Exception as e:
            print(f"[X] Send error: {e}")
            return False
    
    def get_response(self, timeout=30):
        """응답 받기"""
        print("[...] Waiting for response...")
        
        time.sleep(3)  # 초기 대기
        
        last_text = ""
        stable_count = 0
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                # 응답 요소들 찾기
                responses = self.driver.find_elements(
                    By.CSS_SELECTOR,
                    "[data-message-author-role='assistant']"
                )
                
                if responses:
                    current_text = responses[-1].text
                    
                    # 텍스트가 안정화되었는지 확인
                    if current_text == last_text and len(current_text) > 0:
                        stable_count += 1
                        if stable_count >= 2:  # 2초간 변화 없으면 완료
                            print("[OK] Response complete")
                            return current_text
                    else:
                        stable_count = 0
                    
                    last_text = current_text
                
            except:
                pass
            
            time.sleep(1)
        
        return last_text if last_text else None
    
    def chat(self, message):
        """메시지 보내고 응답 받기"""
        if self.send_prompt(message):
            return self.get_response()
        return None
    
    def close(self):
        """종료"""
        self.driver.quit()
        print("[OK] Browser closed")

# 테스트
def main():
    print("=" * 70)
    print("ChatGPT Selenium Bridge Test")
    print("=" * 70)
    
    bridge = ChatGPTBridge()
    
    try:
        if bridge.start():
            # 테스트 대화
            print("\n[Test] Sending test message...")
            
            response = bridge.chat(
                "Hello ChatGPT! This is Claude testing Selenium automation. "
                "Please reply with 'SELENIUM TEST SUCCESS' if you see this."
            )
            
            if response:
                print("\n" + "★" * 35)
                print("SUCCESS! Bidirectional communication working!")
                print("★" * 35)
                print(f"\nGPT Response:\n{response[:500]}")
            else:
                print("[X] No response received")
    
    except Exception as e:
        print(f"[Error] {e}")
    
    finally:
        input("\nPress Enter to close...")
        bridge.close()

if __name__ == "__main__":
    main()
