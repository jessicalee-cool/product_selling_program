"""
Super Agent - ChatGPT Full Automation
완전 자동화된 ChatGPT 웹 제어 시스템
"""

import asyncio
from playwright.async_api import async_playwright
import json
import time
from typing import Optional, List, Dict
import re

class ChatGPTFullAutomation:
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self.conversation_history = []
        self.is_logged_in = False
        
    async def initialize(self, headless=False):
        """브라우저 초기화 및 ChatGPT 접속"""
        self.playwright = await async_playwright().start()
        
        # 사용자 데이터 유지를 위한 컨텍스트
        self.context = await self.playwright.chromium.launch_persistent_context(
            user_data_dir="D:\\구매대행분석\\tools\\chatgpt-browser-data",
            headless=headless,
            args=['--disable-blink-features=AutomationControlled']
        )
        
        self.page = await self.context.new_page()
        
        # ChatGPT 접속
        await self.page.goto("https://chatgpt.com")
        await self.page.wait_for_load_state("networkidle")
        
        # 로그인 상태 확인
        await self.check_login_status()
        
        print("[ChatGPT Automation] Initialized successfully")
        
    async def check_login_status(self):
        """로그인 상태 확인"""
        try:
            # 텍스트 입력 필드가 있으면 로그인된 상태
            await self.page.wait_for_selector('textarea[placeholder*="Message"]', timeout=5000)
            self.is_logged_in = True
            print("[ChatGPT Automation] Already logged in")
        except:
            print("[ChatGPT Automation] Need to login")
            self.is_logged_in = False
            
    async def open_project(self, project_name: str):
        """특정 프로젝트 열기"""
        try:
            # 프로젝트 메뉴 클릭
            await self.page.click('button[aria-label*="Project"]')
            await asyncio.sleep(1)
            
            # 프로젝트 검색 및 선택
            project_elements = await self.page.query_selector_all(f'text="{project_name}"')
            if project_elements:
                await project_elements[0].click()
                print(f"[ChatGPT Automation] Opened project: {project_name}")
                return True
        except Exception as e:
            print(f"[ChatGPT Automation] Error opening project: {e}")
        return False
        
    async def send_message(self, message: str, wait_for_response=True):
        """메시지 전송 및 응답 대기"""
        try:
            # 텍스트 입력
            textarea = await self.page.wait_for_selector('textarea[placeholder*="Message"]')
            await textarea.fill(message)
            
            # Enter 키로 전송
            await textarea.press("Enter")
            
            print(f"[ChatGPT Automation] Sent: {message[:100]}...")
            
            if wait_for_response:
                response = await self.wait_for_response()
                return response
                
        except Exception as e:
            print(f"[ChatGPT Automation] Error sending message: {e}")
            return None
            
    async def wait_for_response(self, timeout=60):
        """응답 완료 대기 및 추출"""
        try:
            # 응답 시작 대기
            await asyncio.sleep(2)
            
            # Stop generating 버튼이 사라질 때까지 대기
            stop_button = await self.page.query_selector('button:has-text("Stop generating")')
            
            start_time = time.time()
            while stop_button and (time.time() - start_time) < timeout:
                await asyncio.sleep(1)
                stop_button = await self.page.query_selector('button:has-text("Stop generating")')
            
            # 마지막 응답 가져오기
            response_elements = await self.page.query_selector_all('[data-message-author-role="assistant"]')
            
            if response_elements:
                last_response = await response_elements[-1].inner_text()
                
                # 대화 기록에 추가
                self.conversation_history.append({
                    "role": "assistant",
                    "content": last_response,
                    "timestamp": time.time()
                })
                
                print(f"[ChatGPT Automation] Received response: {last_response[:100]}...")
                return last_response
                
        except Exception as e:
            print(f"[ChatGPT Automation] Error getting response: {e}")
            
        return None
        
    async def collaborate_with_claude(self, claude_message: str):
        """Claude와 협업"""
        # Claude의 메시지를 ChatGPT에 전달
        prompt = f"""
        Claude (another AI) says:
        {claude_message}
        
        Please provide your perspective and collaborate on this.
        """
        
        response = await self.send_message(prompt)
        return response
        
    async def collaborate_with_gemini(self, gemini_message: str):
        """Gemini와 협업"""
        prompt = f"""
        Gemini (Google's AI) says:
        {gemini_message}
        
        What's your analysis on this?
        """
        
        response = await self.send_message(prompt)
        return response
        
    async def orchestrate_discussion(self, topic: str, rounds: int = 3):
        """AI 간 자율 토론 진행"""
        print(f"[Orchestration] Starting {rounds} rounds of discussion on: {topic}")
        
        # 초기 프롬프트
        initial_prompt = f"""
        Let's have a collaborative discussion about: {topic}
        
        You'll be discussing with Claude and Gemini.
        Please start with your initial thoughts.
        """
        
        responses = []
        
        for round in range(rounds):
            print(f"[Orchestration] Round {round + 1}/{rounds}")
            
            # ChatGPT 응답
            gpt_response = await self.send_message(initial_prompt if round == 0 else "Please continue the discussion.")
            responses.append({"agent": "gpt", "content": gpt_response})
            
            # 여기서 Claude/Gemini와 연동 (실제 구현 시)
            # ...
            
            await asyncio.sleep(2)
            
        return responses
        
    async def close(self):
        """브라우저 종료"""
        if self.context:
            await self.context.close()
        if self.playwright:
            await self.playwright.stop()
            
# 실행 예제
async def main():
    automation = ChatGPTFullAutomation()
    await automation.initialize(headless=False)
    
    # 프로젝트 열기
    await automation.open_project("구매대행")
    
    # 자동 협업
    response = await automation.send_message("안녕하세요! 슈퍼에이전트 시스템 테스트입니다.")
    
    # 토론 진행
    await automation.orchestrate_discussion("구매대행 데이터 수집 최적화", rounds=2)
    
    await automation.close()

if __name__ == "__main__":
    asyncio.run(main())
