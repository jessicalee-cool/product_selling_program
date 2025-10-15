"""
Stable WebSocket Server for AI Collaboration
안정적인 WebSocket 서버 - 연결 유지 개선
"""

import asyncio
import websockets
import json
from datetime import datetime
import signal
import sys

class StableAIServer:
    def __init__(self):
        self.clients = set()
        self.port = 8768  # 새 포트
        self.running = True
        
    async def handler(self, websocket):
        """WebSocket 연결 핸들러"""
        # 클라이언트 등록
        self.clients.add(websocket)
        client_addr = websocket.remote_address
        print(f"[CONNECTED] Client {client_addr} - Total: {len(self.clients)}")
        
        try:
            # 환영 메시지
            await websocket.send(json.dumps({
                "type": "system",
                "speaker": "System",
                "content": "Connected to AI Collaboration Server",
                "timestamp": datetime.now().isoformat()
            }))
            
            # 연결 유지 (ping/pong)
            await websocket.ping()
            
            # 클라이언트 메시지 대기
            async for message in websocket:
                try:
                    data = json.loads(message)
                    print(f"[RECEIVED] {data}")
                    
                    # 메시지 타입이 'message'인 경우 모든 클라이언트에 브로드캐스트
                    if data.get("type") == "message":
                        # 모든 연결된 클라이언트에게 전송
                        for client in self.clients:
                            try:
                                await client.send(json.dumps(data))
                                print(f"[BROADCAST] to {client.remote_address}")
                            except:
                                pass
                    
                    # 에코백 (테스트용)
                    elif data.get("type") == "ping":
                        await websocket.send(json.dumps({
                            "type": "pong",
                            "timestamp": datetime.now().isoformat()
                        }))
                except json.JSONDecodeError:
                    print(f"[ERROR] Invalid JSON: {message}")
                    
        except websockets.exceptions.ConnectionClosed:
            print(f"[DISCONNECTED] Client {client_addr}")
        except Exception as e:
            print(f"[ERROR] {e}")
        finally:
            # 클라이언트 제거
            self.clients.discard(websocket)
            print(f"[CLEANUP] Remaining clients: {len(self.clients)}")
    
    async def broadcast_message(self, speaker, content):
        """모든 클라이언트에 메시지 전송"""
        if not self.clients:
            print("[WARNING] No clients connected")
            return
            
        message = json.dumps({
            "type": "message",
            "speaker": speaker,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        
        # 연결 끊긴 클라이언트 추적
        disconnected = set()
        
        for client in self.clients:
            try:
                await client.send(message)
                print(f"[SENT] to {client.remote_address}")
            except websockets.exceptions.ConnectionClosed:
                disconnected.add(client)
                print(f"[FAILED] Client disconnected")
            except Exception as e:
                print(f"[ERROR] Send failed: {e}")
                disconnected.add(client)
        
        # 끊긴 연결 제거
        for client in disconnected:
            self.clients.discard(client)
    
    async def demo_conversation(self):
        """데모 대화 전송"""
        await asyncio.sleep(3)  # 연결 대기
        
        conversations = [
            ("Claude", "Welcome to the AI Collaboration Dashboard! Let's discuss WebSocket stability."),
            ("ChatGPT", "WebSocket connections can be tricky. Key factors: network stability, server configuration, and proper error handling."),
            ("Gemini", "I recommend implementing heartbeat/ping-pong mechanism, automatic reconnection, and connection state management."),
            ("Claude", "Excellent points! Let's implement these best practices for a stable real-time connection.")
        ]
        
        for speaker, content in conversations:
            await self.broadcast_message(speaker, content)
            await asyncio.sleep(2)
    
    async def start(self):
        """서버 시작"""
        print(f"[START] WebSocket server on ws://localhost:{self.port}")
        
        # 서버 생성
        async with websockets.serve(
            self.handler, 
            "localhost", 
            self.port,
            ping_interval=20,  # 20초마다 ping
            ping_timeout=10,   # 10초 timeout
            max_size=10**6,    # 1MB max message
            compression=None   # 압축 비활성화 (안정성)
        ) as server:
            print(f"[READY] Server listening on port {self.port}")
            
            # 데모 대화 시작
            demo_task = asyncio.create_task(self.demo_conversation())
            
            # 서버 계속 실행
            try:
                await asyncio.Future()  # 무한 대기
            except KeyboardInterrupt:
                print("\n[STOP] Server shutting down...")
                self.running = False

def signal_handler(sig, frame):
    print('\n[INTERRUPT] Shutting down gracefully...')
    sys.exit(0)

if __name__ == "__main__":
    # Ctrl+C 핸들러
    signal.signal(signal.SIGINT, signal_handler)
    
    # 서버 실행
    server = StableAIServer()
    
    try:
        asyncio.run(server.start())
    except KeyboardInterrupt:
        print("[EXIT] Server stopped")
    except Exception as e:
        print(f"[FATAL] Server error: {e}")
