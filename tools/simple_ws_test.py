"""
간단한 WebSocket 연결 테스트
"""

import websocket
import json
import threading
import time

def on_message(ws, message):
    print(f"[Received] {message}")
    data = json.loads(message)
    
    if data.get('type') == 'registered':
        print("[OK] Successfully registered as GUI client")
        
        # 상태 확인
        ws.send(json.dumps({'type': 'status'}))
        
    elif data.get('type') == 'status_response':
        print(f"[Status] ChatGPT connected: {data.get('chatgpt_connected')}")
        
        # 테스트 메시지 전송
        test_msg = "Hello ChatGPT! This is a test from Claude's bridge."
        ws.send(json.dumps({
            'type': 'send_to_chatgpt',
            'message': test_msg
        }))
        print(f"[Sent] {test_msg}")

def on_error(ws, error):
    print(f"[Error] {error}")

def on_close(ws, close_status_code, close_msg):
    print(f"[Closed] Code: {close_status_code}, Message: {close_msg}")

def on_open(ws):
    print("[Connected] Registering as GUI client...")
    ws.send(json.dumps({
        'type': 'register',
        'client': 'gui'
    }))

if __name__ == "__main__":
    print("=" * 50)
    print("Simple WebSocket Test")
    print("=" * 50)
    
    websocket.enableTrace(False)
    ws = websocket.WebSocketApp("ws://localhost:8766",
                                on_open=on_open,
                                on_message=on_message,
                                on_error=on_error,
                                on_close=on_close)
    
    ws.run_forever()
