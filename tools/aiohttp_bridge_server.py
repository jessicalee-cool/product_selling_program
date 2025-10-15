"""
Simple WebSocket Bridge Server
"""

from aiohttp import web
import aiohttp
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 전역 변수
clients = {}
chatgpt_client = None
gui_clients = []

async def websocket_handler(request):
    """WebSocket 핸들러"""
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    
    client_id = id(ws)
    clients[client_id] = ws
    logger.info(f"Client {client_id} connected")
    
    try:
        async for msg in ws:
            if msg.type == aiohttp.WSMsgType.TEXT:
                data = msg.json()
                logger.info(f"Received: {data}")
                
                # 메시지 처리
                if data.get('type') == 'register':
                    if data.get('client') == 'chatgpt':
                        global chatgpt_client
                        chatgpt_client = ws
                        logger.info("ChatGPT registered")
                    elif data.get('client') == 'gui':
                        gui_clients.append(ws)
                        logger.info("GUI registered")
                    
                    await ws.send_json({'type': 'registered', 'id': client_id})
                
                elif data.get('type') == 'send_to_chatgpt':
                    if chatgpt_client:
                        await chatgpt_client.send_json({
                            'type': 'send_message',
                            'message': data.get('message')
                        })
                        logger.info("Forwarded to ChatGPT")
                    else:
                        await ws.send_json({'type': 'error', 'message': 'ChatGPT not connected'})
                
                elif data.get('type') == 'response_from_chatgpt':
                    # GUI 클라이언트들에게 전달
                    for gui in gui_clients:
                        try:
                            await gui.send_json({
                                'type': 'chatgpt_response',
                                'message': data.get('message')
                            })
                        except:
                            pass
                    logger.info("Response forwarded to GUI")
                
                elif data.get('type') == 'status':
                    await ws.send_json({
                        'type': 'status_response',
                        'chatgpt_connected': chatgpt_client is not None,
                        'gui_clients': len(gui_clients)
                    })
                    
            elif msg.type == aiohttp.WSMsgType.ERROR:
                logger.error(f'WebSocket error: {ws.exception()}')
                
    except Exception as e:
        logger.error(f"Error: {e}")
    finally:
        # 클라이언트 제거
        if ws == chatgpt_client:
            chatgpt_client = None
            logger.info("ChatGPT disconnected")
        if ws in gui_clients:
            gui_clients.remove(ws)
            logger.info("GUI disconnected")
        
        del clients[client_id]
        logger.info(f"Client {client_id} disconnected")
    
    return ws

async def index(request):
    """홈페이지"""
    return web.Response(text="ChatGPT Bridge Server Running", content_type='text/html')

def create_app():
    """앱 생성"""
    app = web.Application()
    app.router.add_get('/', index)
    app.router.add_get('/ws', websocket_handler)
    return app

if __name__ == '__main__':
    print("=" * 50)
    print("ChatGPT Bridge Server (aiohttp)")
    print("WebSocket URL: ws://localhost:8767/ws")
    print("=" * 50)
    
    app = create_app()
    web.run_app(app, host='localhost', port=8767)
