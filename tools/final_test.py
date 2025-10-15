"""
Final Test for lencx/ChatGPT Bridge
"""

import asyncio
import aiohttp
import json

async def test_bridge():
    print("=" * 60)
    print("FINAL TEST: lencx/ChatGPT Bridge")
    print("=" * 60)
    
    session = aiohttp.ClientSession()
    
    try:
        # WebSocket 연결
        async with session.ws_connect('ws://localhost:8767/ws') as ws:
            print("[OK] Connected to bridge server")
            
            # GUI로 등록
            await ws.send_str(json.dumps({
                'type': 'register',
                'client': 'gui'
            }))
            
            # 응답 대기
            msg = await ws.receive()
            data = json.loads(msg.data)
            print(f"[OK] Registration: {data}")
            
            # 상태 확인
            await ws.send_str(json.dumps({'type': 'status'}))
            msg = await ws.receive()
            data = json.loads(msg.data)
            print(f"[Status] ChatGPT connected: {data.get('chatgpt_connected')}")
            
            # 테스트 메시지 전송
            test_message = "Hello GPT! This is Claude testing the bridge. Reply with 'SUCCESS' if you see this."
            print(f"\n[Sending]: {test_message}")
            
            await ws.send_str(json.dumps({
                'type': 'send_to_chatgpt',
                'message': test_message
            }))
            
            # 응답 대기 (30초)
            print("[Waiting for response...]")
            
            try:
                msg = await asyncio.wait_for(ws.receive(), timeout=30.0)
                data = json.loads(msg.data)
                
                if data.get('type') == 'chatgpt_response':
                    print("\n" + "★" * 30)
                    print("SUCCESS! Bidirectional communication working!")
                    print(f"GPT Response: {data.get('message')[:200]}")
                    print("★" * 30)
                else:
                    print(f"[Received]: {data}")
                    
            except asyncio.TimeoutError:
                print("\n[Timeout] No response after 30 seconds")
                print("\nTroubleshooting:")
                print("1. Check if ChatGPT window shows 'Bridge: Connected'")
                print("2. Restart ChatGPT if needed")
                print("3. Check browser console with F12")
                
    except Exception as e:
        print(f"[Error] {e}")
    finally:
        await session.close()

if __name__ == "__main__":
    asyncio.run(test_bridge())
