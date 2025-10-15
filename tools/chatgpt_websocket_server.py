"""
ChatGPT WebSocket Bridge Server - 수정 버전
"""

import asyncio
import websockets
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ChatGPTBridgeServer:
    def __init__(self):
        self.clients = {}
        self.chatgpt_client = None
        self.gui_clients = set()
        
    async def handler(self, websocket, path):
        """WebSocket 연결 핸들러"""
        client_id = f"client_{id(websocket)}"
        logger.info(f"New connection: {client_id}")
        
        try:
            async for message in websocket:
                try:
                    data = json.loads(message)
                    logger.info(f"Received: {data.get('type')} from {client_id}")
                    
                    if data.get('type') == 'register':
                        client_type = data.get('client')
                        
                        if client_type == 'chatgpt':
                            self.chatgpt_client = websocket
                            logger.info("ChatGPT client registered")
                        elif client_type == 'gui':
                            self.gui_clients.add(websocket)
                            logger.info("GUI client registered")
                            
                        # 등록 확인 응답
                        await websocket.send(json.dumps({
                            'type': 'registered',
                            'client_id': client_id
                        }))
                        
                    elif data.get('type') == 'send_to_chatgpt':
                        # ChatGPT로 메시지 전달
                        if self.chatgpt_client:
                            await self.chatgpt_client.send(json.dumps({
                                'type': 'send_message',
                                'message': data.get('message')
                            }))
                            logger.info("Message forwarded to ChatGPT")
                        else:
                            await websocket.send(json.dumps({
                                'type': 'error',
                                'message': 'ChatGPT not connected'
                            }))
                            
                    elif data.get('type') == 'response_from_chatgpt':
                        # ChatGPT 응답을 GUI로 전달
                        response = {
                            'type': 'chatgpt_response',
                            'message': data.get('message')
                        }
                        
                        for client in self.gui_clients:
                            try:
                                await client.send(json.dumps(response))
                            except:
                                pass
                                
                        logger.info("Response forwarded to GUI clients")
                        
                    elif data.get('type') == 'status':
                        # 상태 응답
                        await websocket.send(json.dumps({
                            'type': 'status_response',
                            'chatgpt_connected': self.chatgpt_client is not None,
                            'gui_clients': len(self.gui_clients)
                        }))
                        
                except json.JSONDecodeError as e:
                    logger.error(f"JSON error: {e}")
                    await websocket.send(json.dumps({
                        'type': 'error',
                        'message': 'Invalid JSON'
                    }))
                    
        except websockets.exceptions.ConnectionClosed:
            logger.info(f"Connection closed: {client_id}")
        finally:
            # 클라이언트 제거
            if websocket == self.chatgpt_client:
                self.chatgpt_client = None
                logger.info("ChatGPT client disconnected")
            if websocket in self.gui_clients:
                self.gui_clients.remove(websocket)
                logger.info("GUI client disconnected")

async def main():
    """메인 함수"""
    server = ChatGPTBridgeServer()
    
    logger.info("=" * 50)
    logger.info("ChatGPT WebSocket Bridge Server v2")
    logger.info("Running on ws://localhost:8766")
    logger.info("=" * 50)
    
    async with websockets.serve(server.handler, "localhost", 8766):
        await asyncio.Future()  # 무한 실행

if __name__ == "__main__":
    asyncio.run(main())
