"""
ChatGPT Bridge 테스트 클라이언트
"""

import asyncio
import websockets
import json
import time

async def test_connection():
    """연결 테스트"""
    try:
        async with websockets.connect('ws://localhost:8766') as websocket:
            print("[TEST] Connected to bridge server")
            
            # 1. GUI 클라이언트로 등록
            await websocket.send(json.dumps({
                'type': 'register',
                'client': 'gui'
            }))
            
            response = await websocket.recv()
            data = json.loads(response)
            print(f"[TEST] Registration response: {data}")
            
            # 2. 상태 확인
            await websocket.send(json.dumps({
                'type': 'status'
            }))
            
            response = await websocket.recv()
            data = json.loads(response)
            print(f"[TEST] Status: ChatGPT connected = {data.get('chatgpt_connected')}")
            
            # 3. 테스트 메시지 전송
            test_message = "Hello ChatGPT! This is a test message from Claude's bridge system. Please respond with 'TEST SUCCESS' if you receive this."
            
            print(f"[TEST] Sending message: {test_message[:50]}...")
            await websocket.send(json.dumps({
                'type': 'send_to_chatgpt',
                'message': test_message
            }))
            
            # 4. 응답 대기
            print("[TEST] Waiting for response...")
            try:
                # 30초 동안 응답 대기
                response = await asyncio.wait_for(websocket.recv(), timeout=30.0)
                data = json.loads(response)
                
                if data.get('type') == 'chatgpt_response':
                    print(f"[SUCCESS] Got response from ChatGPT: {data.get('message')[:100]}...")
                else:
                    print(f"[INFO] Received: {data}")
                    
            except asyncio.TimeoutError:
                print("[WARNING] No response received within 30 seconds")
                print("[INFO] This might mean:")
                print("  1. ChatGPT desktop app is not running")
                print("  2. The automation script is not injected")
                print("  3. ChatGPT is still processing")
                
    except Exception as e:
        print(f"[ERROR] Connection failed: {e}")
        print("\n[TROUBLESHOOTING]")
        print("1. Make sure the WebSocket server is running")
        print("2. Check if port 8766 is not blocked")
        print("3. Verify the server started without errors")

# 실행
if __name__ == "__main__":
    print("=" * 50)
    print("ChatGPT Bridge Test Client")
    print("=" * 50)
    
    asyncio.run(test_connection())
    
    print("\n[TEST COMPLETE]")
