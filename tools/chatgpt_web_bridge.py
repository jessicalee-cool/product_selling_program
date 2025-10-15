from playwright.sync_api import sync_playwright
import asyncio
import websockets
import json
import base64

class ChatGPTWebBridge:
    """ChatGPT 웹 버전 양방향 통신 브릿지"""
    
    def __init__(self):
        self.browser = None
        self.page = None
        self.ws_server = None
        
    async def start_websocket_server(self):
        """WebSocket 서버 시작 (Claude와 통신)"""
        async def handler(websocket, path):
            async for message in websocket:
                data = json.loads(message)
                
                if data['type'] == 'send':
                    # ChatGPT에 메시지 전송
                    response = await self.send_to_chatgpt(data['message'])
                    # Claude에게 응답 전달
                    await websocket.send(json.dumps({
                        'type': 'response',
                        'message': response
                    }))
        
        self.ws_server = await websockets.serve(handler, "localhost", 8765)
        print("✅ WebSocket 서버 시작 (포트: 8765)")
    
    def start_browser(self):
        """브라우저 시작 및 ChatGPT 로그인"""
        playwright = sync_playwright().start()
        
        # 브라우저 시작 (확장 프로그램으로 CSP 우회 가능)
        self.browser = playwright.chromium.launch(
            headless=False,
            args=[
                '--disable-web-security',  # CSP 비활성화
                '--disable-features=IsolateOrigins,site-per-process',
                '--disable-site-isolation-trials'
            ]
        )
        
        self.page = self.browser.new_page()
        self.page.goto("https://chatgpt.com")
        print("✅ ChatGPT 웹 페이지 열림")
        
        # 로그인 대기
        input("ChatGPT에 로그인 후 Enter를 누르세요...")
        
    async def send_to_chatgpt(self, message):
        """ChatGPT에 메시지 전송 및 응답 수신"""
        try:
            # Base64 인코딩 (한국어)
            if any(ord(c) > 127 for c in message):
                encoded = base64.b64encode(message.encode('utf-8')).decode('ascii')
                message = f"Base64: {encoded}"
            
            # 메시지 입력
            await self.page.fill('textarea', message)
            await self.page.press('textarea', 'Enter')
            
            # 응답 대기
            await self.page.wait_for_selector('[data-message-author-role="assistant"]', timeout=30000)
            
            # 마지막 응답 가져오기
            responses = await self.page.query_selector_all('[data-message-author-role="assistant"]')
            if responses:
                last_response = await responses[-1].inner_text()
                return last_response
            
            return "응답 없음"
            
        except Exception as e:
            return f"오류: {e}"
    
    async def run(self):
        """메인 실행"""
        self.start_browser()
        await self.start_websocket_server()
        
        print("✅ ChatGPT 양방향 브릿지 실행 중...")
        print("Claude에서 WebSocket으로 연결하세요 (ws://localhost:8765)")
        
        await asyncio.Future()  # 무한 대기

if __name__ == "__main__":
    bridge = ChatGPTWebBridge()
    asyncio.run(bridge.run())
