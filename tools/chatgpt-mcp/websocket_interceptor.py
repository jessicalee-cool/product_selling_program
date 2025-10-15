#!/usr/bin/env python3
"""
ChatGPT WebSocket Interceptor using mitmproxy
네트워크 레이어에서 ChatGPT 통신 가로채기
"""
import asyncio
import json
import websocket
from mitmproxy import http, websocket as ws
from mitmproxy.tools.dump import DumpMaster
from mitmproxy import options
from mitmproxy import ctx
import threading
import queue

class ChatGPTInterceptor:
    def __init__(self):
        self.auth_token = None
        self.ws_url = None
        self.message_queue = queue.Queue()
        self.response_queue = queue.Queue()
        
    def request(self, flow: http.HTTPFlow):
        """HTTP 요청 가로채기 - 인증 토큰 캡처"""
        if "chat.openai.com" in flow.request.pretty_host:
            # Authorization 헤더에서 토큰 캡처
            auth_header = flow.request.headers.get("Authorization", "")
            if auth_header.startswith("Bearer "):
                self.auth_token = auth_header
                ctx.log.info(f"Captured auth token: {self.auth_token[:20]}...")
                
            # WebSocket 업그레이드 요청 감지
            if flow.request.headers.get("Upgrade") == "websocket":
                self.ws_url = flow.request.pretty_url
                ctx.log.info(f"WebSocket URL: {self.ws_url}")
    
    def websocket_message(self, flow: ws.WebSocketFlow):
        """WebSocket 메시지 가로채기"""
        for message in flow.messages:
            # 메시지 내용 파싱
            content = message.content
            
            try:
                if isinstance(content, bytes):
                    content = content.decode('utf-8')
                
                data = json.loads(content)
                
                # ChatGPT 응답 감지
                if message.from_server:
                    ctx.log.info(f"Server message: {content[:100]}...")
                    # 응답을 큐에 저장
                    self.response_queue.put(data)
                else:
                    ctx.log.info(f"Client message: {content[:100]}...")
                    
            except json.JSONDecodeError:
                ctx.log.warn(f"Non-JSON message: {content[:50]}...")
            except Exception as e:
                ctx.log.error(f"Error processing message: {e}")

# 직접 WebSocket 클라이언트
class ChatGPTWSClient:
    def __init__(self):
        self.ws = None
        self.auth_token = None
        
    def connect(self, url, token):
        """WebSocket 연결 설정"""
        self.auth_token = token
        headers = {
            "Authorization": token,
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        }
        
        self.ws = websocket.WebSocketApp(
            url,
            header=headers,
            on_open=self.on_open,
            on_message=self.on_message,
            on_error=self.on_error,
            on_close=self.on_close
        )
        
        # 별도 스레드에서 실행
        ws_thread = threading.Thread(target=self.ws.run_forever)
        ws_thread.daemon = True
        ws_thread.start()
    
    def on_open(self, ws):
        print("WebSocket connected")
    
    def on_message(self, ws, message):
        print(f"Received: {message[:100]}...")
    
    def on_error(self, ws, error):
        print(f"Error: {error}")
    
    def on_close(self, ws, close_status_code, close_msg):
        print("WebSocket closed")
    
    def send_message(self, message):
        """메시지 전송"""
        if self.ws:
            payload = {
                "action": "send_message",
                "message": message,
                "conversation_id": None,
                "parent_message_id": None
            }
            self.ws.send(json.dumps(payload))

# mitmproxy 설정 및 실행
def start_proxy():
    """프록시 서버 시작"""
    print("Starting mitmproxy...")
    print("1. Install mitmproxy: pip install mitmproxy")
    print("2. Install certificate: mitm.it")
    print("3. Set system proxy to 127.0.0.1:8080")
    print("4. Run ChatGPT desktop app")
    
    # mitmproxy 옵션 설정
    opts = options.Options(listen_port=8080)
    
    # 인터셉터 추가
    interceptor = ChatGPTInterceptor()
    
    # 프록시 실행
    master = DumpMaster(opts)
    master.addons.add(interceptor)
    
    try:
        asyncio.run(master.run())
    except KeyboardInterrupt:
        master.shutdown()

# 설치 가이드
def print_setup_guide():
    """설정 가이드 출력"""
    guide = """
    === ChatGPT WebSocket Interceptor Setup ===
    
    1. Install required packages:
       pip install mitmproxy websocket-client
    
    2. Install mitmproxy certificate:
       - Run: mitmproxy
       - Open browser: http://mitm.it
       - Download and install certificate for your OS
    
    3. Configure Windows proxy:
       - Settings > Network & Internet > Proxy
       - Manual proxy setup: ON
       - Address: 127.0.0.1
       - Port: 8080
    
    4. Run this script:
       python websocket_interceptor.py
    
    5. Open ChatGPT desktop app
       - Login normally
       - The script will capture WebSocket traffic
    
    6. Check captured data:
       - Auth tokens and WebSocket messages will be logged
       - You can then use these to create direct WebSocket client
    """
    print(guide)

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "setup":
        print_setup_guide()
    elif len(sys.argv) > 1 and sys.argv[1] == "proxy":
        start_proxy()
    else:
        print("Usage:")
        print("  python websocket_interceptor.py setup  - Show setup guide")
        print("  python websocket_interceptor.py proxy  - Start proxy server")
