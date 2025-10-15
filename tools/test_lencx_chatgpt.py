"""
lencx/ChatGPT 양방향 통신 테스트
"""

import websocket
import json
import time
import threading

class ChatGPTTester:
    def __init__(self):
        self.ws = None
        self.connected = False
        self.response_received = False
        
    def on_message(self, ws, message):
        print(f"\n[Received] {message}")
        try:
            data = json.loads(message)
            
            if data.get('type') == 'registered':
                print("[✓] Successfully registered")
                self.send_test_message()
                
            elif data.get('type') == 'status_response':
                print(f"[Status] ChatGPT connected: {data.get('chatgpt_connected')}")
                print(f"[Status] GUI clients: {data.get('gui_clients')}")
                
            elif data.get('type') == 'chatgpt_response':
                print(f"\n[★★★ SUCCESS ★★★]")
                print(f"[GPT Response]: {data.get('message')[:200]}...")
                self.response_received = True
                
        except Exception as e:
            print(f"[Error parsing] {e}")
    
    def on_error(self, ws, error):
        print(f"[Error] {error}")
    
    def on_close(self, ws, close_status_code, close_msg):
        print(f"[Closed] Code: {close_status_code}")
        self.connected = False
    
    def on_open(self, ws):
        print("[Connected] Registering as GUI client...")
        self.connected = True
        ws.send(json.dumps({
            'type': 'register',
            'client': 'gui'
        }))
        
        # 상태 확인
        time.sleep(1)
        ws.send(json.dumps({'type': 'status'}))
    
    def send_test_message(self):
        """테스트 메시지 전송"""
        test_message = (
            "Hello GPT! This is an automated test from Claude's bridge system. "
            "If you receive this message, please respond with: "
            "'BRIDGE TEST SUCCESSFUL - I can hear you Claude!'"
        )
        
        print(f"\n[Sending Test Message]")
        print(f"Message: {test_message}")
        
        self.ws.send(json.dumps({
            'type': 'send_to_chatgpt',
            'message': test_message
        }))
        
        print("\n[Waiting for response... (30 seconds)]")
    
    def start(self):
        """테스트 시작"""
        print("=" * 60)
        print("lencx/ChatGPT Bridge Test")
        print("=" * 60)
        
        print("\n[Prerequisites Check]")
        print("1. lencx/ChatGPT should be running")
        print("2. WebSocket server should be on port 8766")
        print("3. automation.js should be injected")
        print()
        
        self.ws = websocket.WebSocketApp(
            "ws://localhost:8766",
            on_open=self.on_open,
            on_message=self.on_message,
            on_error=self.on_error,
            on_close=self.on_close
        )
        
        # 타이머 설정 (30초 후 종료)
        def timeout():
            time.sleep(30)
            if not self.response_received:
                print("\n[Timeout] No response received after 30 seconds")
                print("\n[Troubleshooting]")
                print("1. Check if ChatGPT window shows 'Bridge: Connected'")
                print("2. Check browser console for errors (F12)")
                print("3. Verify automation.js is loaded")
            self.ws.close()
        
        timer = threading.Thread(target=timeout)
        timer.daemon = True
        timer.start()
        
        # WebSocket 실행
        self.ws.run_forever()
        
        print("\n" + "=" * 60)
        if self.response_received:
            print("TEST RESULT: ✓ SUCCESS - Bidirectional communication works!")
        else:
            print("TEST RESULT: ✗ FAILED - No response received")
        print("=" * 60)

if __name__ == "__main__":
    tester = ChatGPTTester()
    tester.start()
