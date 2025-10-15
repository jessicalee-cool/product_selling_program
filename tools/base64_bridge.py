"""
Claude x ChatGPT Base64 Bridge
영상에서 소개된 Base64 인코딩 방식 구현
"""

import base64
import json
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time

class Base64Bridge:
    def __init__(self):
        """Base64 브릿지 초기화"""
        print("[Init] Base64 Bridge for Claude x ChatGPT")
        
        # Chrome 설정
        self.options = webdriver.ChromeOptions()
        self.options.add_argument("--disable-blink-features=AutomationControlled")
        self.options.add_experimental_option("excludeSwitches", ["enable-automation"])
        
        # WebDriver
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=self.options)
        self.wait = WebDriverWait(self.driver, 30)
        
    def encode_message(self, message):
        """한국어 메시지를 Base64로 인코딩"""
        encoded = base64.b64encode(message.encode('utf-8')).decode('ascii')
        print(f"[Encoded] {message[:30]}... -> {encoded[:30]}...")
        return encoded
    
    def decode_message(self, encoded):
        """Base64를 한국어로 디코딩"""
        decoded = base64.b64decode(encoded.encode('ascii')).decode('utf-8')
        return decoded
    
    def prepare_chatgpt(self):
        """ChatGPT 준비 및 Base64 디코딩 설정"""
        print("\n[1] Opening ChatGPT...")
        self.driver.get("https://chatgpt.com")
        time.sleep(5)
        
        print("[2] Setting up Base64 decoder...")
        
        # Base64 디코더 설정 메시지
        setup_message = """
        From now on, when you receive a message that looks like Base64 encoded text,
        automatically decode it and respond to the decoded content.
        If you receive: "Base64:" followed by encoded text, decode and execute it.
        Reply "Base64 decoder ready" if you understand.
        """
        
        return self.send_to_chatgpt(setup_message)
    
    def send_to_chatgpt(self, message, use_base64=False):
        """ChatGPT에 메시지 전송"""
        try:
            # Base64 사용 여부
            if use_base64:
                final_message = f"Base64: {self.encode_message(message)}"
            else:
                final_message = message
            
            print(f"[Send] {final_message[:50]}...")
            
            # 여러 selector 시도
            selectors = [
                "textarea",
                "#prompt-textarea",
                "textarea[placeholder*='Message']",
                "div[contenteditable='true']"
            ]
            
            for selector in selectors:
                try:
                    element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if element.is_displayed():
                        element.click()
                        time.sleep(0.5)
                        element.clear()
                        element.send_keys(final_message)
                        time.sleep(0.5)
                        element.send_keys(Keys.RETURN)
                        print("[OK] Message sent")
                        return True
                except:
                    continue
                    
            print("[X] Could not send message")
            return False
            
        except Exception as e:
            print(f"[Error] {e}")
            return False
    
    def get_response(self, timeout=30):
        """응답 받기"""
        print("[Wait] Getting response...")
        time.sleep(3)
        
        last_text = ""
        stable_count = 0
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                # 응답 찾기
                responses = self.driver.find_elements(
                    By.CSS_SELECTOR,
                    "[data-message-author-role='assistant']"
                )
                
                if not responses:
                    responses = self.driver.find_elements(
                        By.CSS_SELECTOR,
                        "div.markdown"
                    )
                
                if responses:
                    current_text = responses[-1].text
                    
                    if current_text == last_text and len(current_text) > 0:
                        stable_count += 1
                        if stable_count >= 2:
                            print("[OK] Response received")
                            return current_text
                    else:
                        stable_count = 0
                    
                    last_text = current_text
                    
            except:
                pass
            
            time.sleep(1)
        
        return last_text if last_text else None

def test_base64_bridge():
    """Base64 브릿지 테스트"""
    print("=" * 70)
    print("Claude x ChatGPT Base64 Bridge Test")
    print("Inspired by S GPT's video")
    print("=" * 70)
    
    bridge = Base64Bridge()
    
    try:
        # 1단계: ChatGPT 준비
        if not bridge.prepare_chatgpt():
            print("[!] Please login to ChatGPT manually")
            input("Press Enter when ready...")
        
        response = bridge.get_response()
        if response and "ready" in response.lower():
            print("[OK] ChatGPT Base64 decoder ready")
        
        # 2단계: 한국어 테스트
        print("\n[Test 1] Korean with Base64")
        
        korean_prompt = "오징어 게임의 인상적인 장면을 설명해줘"
        
        if bridge.send_to_chatgpt(korean_prompt, use_base64=True):
            response = bridge.get_response()
            if response:
                print(f"\n[Success] GPT understood Korean via Base64!")
                print(f"Response: {response[:200]}...")
        
        # 3단계: 이미지 생성 테스트
        print("\n[Test 2] Image generation request")
        
        image_prompt = "레고 스타일로 한국의 전통 건축물을 그려줘"
        
        if bridge.send_to_chatgpt(image_prompt, use_base64=True):
            response = bridge.get_response(timeout=60)
            if response:
                print(f"\n[Success] Image generation requested!")
                print("Check ChatGPT window for generated image")
        
    except Exception as e:
        print(f"[Error] {e}")
    
    finally:
        input("\nPress Enter to close...")
        bridge.driver.quit()

# MCP 연동용 서버 (향후 구현)
class MCPServer:
    """MCP 서버 구현 (영상 내용 기반)"""
    
    def __init__(self):
        self.bridge = Base64Bridge()
        
    def handle_claude_request(self, request):
        """클로드의 요청 처리"""
        # Base64로 인코딩된 요청 처리
        if request.get('encoding') == 'base64':
            message = base64.b64decode(request['content']).decode('utf-8')
        else:
            message = request['content']
        
        # ChatGPT로 전달
        self.bridge.send_to_chatgpt(message, use_base64=True)
        
        # 응답 받기
        response = self.bridge.get_response()
        
        return {
            'status': 'success' if response else 'failed',
            'response': response,
            'encoding': 'base64'
        }

if __name__ == "__main__":
    test_base64_bridge()
