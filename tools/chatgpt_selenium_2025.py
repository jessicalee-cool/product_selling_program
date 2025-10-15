"""
ChatGPT Selenium Automation - 2025 버전
최신 ChatGPT UI에 맞춰 수정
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
        print("[Setup] Initializing ChatGPT Bridge 2025...")
        
        # Chrome 옵션
        self.options = webdriver.ChromeOptions()
        self.options.add_argument("--disable-blink-features=AutomationControlled")
        self.options.add_experimental_option("excludeSwitches", ["enable-automation"])
        self.options.add_experimental_option('useAutomationExtension', False)
        
        # WebDriver 자동 설치
        print("[Setup] Installing ChromeDriver...")
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=self.options)
        self.wait = WebDriverWait(self.driver, 30)
        
        print("[OK] Bridge initialized")
        
    def start(self):
        """ChatGPT 시작"""
        print("\n[1] Opening ChatGPT...")
        self.driver.get("https://chatgpt.com")
        time.sleep(5)
        
        # 다양한 selector 시도
        input_selectors = [
            "textarea[placeholder*='Message']",
            "textarea[placeholder*='message']",
            "textarea[placeholder*='무엇']",
            "textarea[placeholder*='물어보세요']",
            "#prompt-textarea",
            "textarea#prompt-textarea",
            "div[contenteditable='true']",
            "textarea"
        ]
        
        for selector in input_selectors:
            try:
                element = self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, selector)),
                    timeout=5
                )
                print(f"[OK] Found input with selector: {selector}")
                return True
            except:
                continue
                
        print("[!] Manual login may be required")
        print("    Please log in if needed")
        print("    Waiting 2 minutes...")
        
        # 수동 로그인 대기
        for selector in input_selectors:
            try:
                element = self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, selector)),
                    timeout=120
                )
                print(f"[OK] Ready with selector: {selector}")
                return True
            except:
                continue
                
        print("[X] Could not find input field")
        return False
    
    def send_prompt(self, prompt):
        """프롬프트 전송 - 개선된 버전"""
        try:
            print(f"\n[->] Sending: {prompt[:50]}...")
            
            # 여러 방법 시도
            methods = [
                self._send_by_textarea,
                self._send_by_contenteditable,
                self._send_by_id
            ]
            
            for method in methods:
                if method(prompt):
                    print("[OK] Message sent")
                    return True
                    
            print("[X] All send methods failed")
            return False
            
        except Exception as e:
            print(f"[X] Send error: {e}")
            return False
    
    def _send_by_textarea(self, prompt):
        """textarea로 전송"""
        try:
            # 모든 textarea 찾기
            textareas = self.driver.find_elements(By.TAG_NAME, "textarea")
            
            for textarea in textareas:
                try:
                    # 보이는 textarea만 사용
                    if textarea.is_displayed() and textarea.is_enabled():
                        # 클릭해서 포커스
                        textarea.click()
                        time.sleep(0.5)
                        
                        # 기존 텍스트 지우기
                        textarea.clear()
                        time.sleep(0.5)
                        
                        # 텍스트 입력
                        textarea.send_keys(prompt)
                        time.sleep(0.5)
                        
                        # Enter로 전송
                        textarea.send_keys(Keys.RETURN)
                        return True
                except:
                    continue
                    
        except:
            pass
        return False
    
    def _send_by_contenteditable(self, prompt):
        """contenteditable div로 전송"""
        try:
            divs = self.driver.find_elements(By.CSS_SELECTOR, "div[contenteditable='true']")
            
            for div in divs:
                try:
                    if div.is_displayed():
                        div.click()
                        time.sleep(0.5)
                        
                        # 전체 선택 후 삭제
                        div.send_keys(Keys.CONTROL + "a")
                        div.send_keys(Keys.DELETE)
                        time.sleep(0.5)
                        
                        # 텍스트 입력
                        div.send_keys(prompt)
                        time.sleep(0.5)
                        
                        # Enter로 전송
                        div.send_keys(Keys.RETURN)
                        return True
                except:
                    continue
                    
        except:
            pass
        return False
    
    def _send_by_id(self, prompt):
        """ID로 전송"""
        try:
            element = self.driver.find_element(By.ID, "prompt-textarea")
            element.click()
            time.sleep(0.5)
            element.clear()
            element.send_keys(prompt)
            element.send_keys(Keys.RETURN)
            return True
        except:
            pass
        return False
    
    def get_response(self, timeout=30):
        """응답 받기"""
        print("[...] Waiting for response...")
        
        time.sleep(3)
        
        response_selectors = [
            "[data-message-author-role='assistant']",
            "div.markdown",
            "div.prose",
            "div[class*='message']",
            "div[class*='assistant']"
        ]
        
        last_text = ""
        stable_count = 0
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            for selector in response_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    
                    if elements:
                        # 마지막 요소의 텍스트
                        current_text = elements[-1].text
                        
                        if current_text == last_text and len(current_text) > 0:
                            stable_count += 1
                            if stable_count >= 2:
                                print("[OK] Response complete")
                                return current_text
                        else:
                            stable_count = 0
                        
                        last_text = current_text
                        break
                except:
                    pass
            
            time.sleep(1)
        
        return last_text if last_text else None
    
    def chat(self, message):
        """대화"""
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
    print("ChatGPT Selenium Bridge 2025")
    print("=" * 70)
    
    bridge = ChatGPTBridge()
    
    try:
        if bridge.start():
            print("\n[Test] Ready to send message")
            print("      Please make sure you're logged in to ChatGPT")
            
            input("\nPress Enter when ready...")
            
            response = bridge.chat(
                "Hello ChatGPT! This is Claude testing Selenium automation. "
                "If you receive this message, please reply with 'TEST SUCCESS'."
            )
            
            if response:
                print("\n" + "★" * 35)
                print("SUCCESS! Communication working!")
                print("★" * 35)
                print(f"\nGPT Response:\n{response[:500]}")
            else:
                print("[X] No response received")
                print("    Check if the message was sent in the browser")
        else:
            print("[X] Failed to initialize")
    
    except Exception as e:
        print(f"[Error] {e}")
    
    finally:
        input("\nPress Enter to close...")
        bridge.close()

if __name__ == "__main__":
    main()
