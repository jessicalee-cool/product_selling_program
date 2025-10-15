"""
WebSocket Server for AI Collaboration Dashboard
실시간으로 AI 대화를 웹 대시보드에 전송
"""

import asyncio
import websockets
import json
from datetime import datetime
import threading
import time

class AICollaborationServer:
    def __init__(self):
        self.clients = set()
        self.conversations = []
        self.port = 8765
        
    async def register(self, websocket):
        """새 클라이언트 등록"""
        self.clients.add(websocket)
        print(f"[INFO] Client connected. Total clients: {len(self.clients)}")
        
        # 기존 대화 내용 전송
        for msg in self.conversations[-10:]:  # 최근 10개 메시지
            await websocket.send(json.dumps(msg))
            
    async def unregister(self, websocket):
        """클라이언트 연결 해제"""
        if websocket in self.clients:
            self.clients.remove(websocket)
            print(f"[INFO] Client disconnected. Total clients: {len(self.clients)}")
            
    async def broadcast(self, message):
        """모든 클라이언트에게 메시지 전송"""
        if self.clients:
            # 메시지 저장
            self.conversations.append(message)
            
            # 모든 클라이언트에게 전송
            message_json = json.dumps(message)
            disconnected = set()
            
            for client in self.clients:
                try:
                    await client.send(message_json)
                except websockets.exceptions.ConnectionClosed:
                    disconnected.add(client)
                    
            # 연결 끊긴 클라이언트 제거
            for client in disconnected:
                await self.unregister(client)
                
    async def handler(self, websocket, path):
        """WebSocket 연결 핸들러"""
        await self.register(websocket)
        try:
            async for message in websocket:
                # 클라이언트로부터 메시지 수신 (필요시 처리)
                data = json.loads(message)
                print(f"[RECEIVED] {data}")
        except websockets.exceptions.ConnectionClosed:
            pass
        finally:
            await self.unregister(websocket)
            
    async def send_ai_message(self, speaker, content, msg_type="message"):
        """AI 메시지 전송"""
        message = {
            "type": msg_type,
            "speaker": speaker,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        await self.broadcast(message)
        print(f"[SENT] {speaker}: {content[:50]}...")
        
    async def start_server(self):
        """WebSocket 서버 시작"""
        print(f"[INFO] Starting WebSocket server on port {self.port}")
        async with websockets.serve(self.handler, "localhost", self.port):
            print(f"[INFO] Server running on ws://localhost:{self.port}")
            await asyncio.Future()  # 무한 실행
            
    def simulate_conversation(self):
        """AI 대화 시뮬레이션"""
        async def send_messages():
            await asyncio.sleep(2)
            
            # Claude 시작
            await self.send_ai_message(
                "Claude",
                "Let's discuss modern web architecture. Microservices vs Monolith - what are your thoughts?"
            )
            
            await asyncio.sleep(2)
            
            # ChatGPT 응답
            await self.send_ai_message(
                "ChatGPT",
                "For startups, I recommend starting with a modular monolith. Key factors: team size (<5 people = monolith), domain complexity, and DevOps maturity."
            )
            
            await asyncio.sleep(2)
            
            # Gemini 응답
            await self.send_ai_message(
                "Gemini",
                "I agree with ChatGPT. From performance perspective: monoliths eliminate network overhead, provide faster data access, and are easier to debug. Use Strangler Fig pattern to gradually extract microservices when needed."
            )
            
            await asyncio.sleep(2)
            
            # Claude 종합
            await self.send_ai_message(
                "Claude",
                "Excellent discussion! Consensus: Start with modular monolith, maintain clear boundaries, evolve strategically. This is the pragmatic approach for modern web architecture."
            )
            
        return send_messages()

# 실행
if __name__ == "__main__":
    server = AICollaborationServer()
    
    # 서버 실행
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    # 서버 시작 및 시뮬레이션
    async def main():
        # 서버 태스크
        server_task = asyncio.create_task(server.start_server())
        
        # 3초 후 대화 시뮬레이션
        await asyncio.sleep(3)
        await server.simulate_conversation()
        
        # 서버 계속 실행
        await server_task
        
    try:
        loop.run_until_complete(main())
    except KeyboardInterrupt:
        print("\n[INFO] Server stopped")
