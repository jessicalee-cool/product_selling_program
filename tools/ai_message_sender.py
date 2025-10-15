"""
AI 대화 시뮬레이터 - WebSocket 클라이언트
실제 AI 대화를 서버로 전송
"""

import asyncio
import websockets
import json
from datetime import datetime

async def send_ai_messages():
    uri = "ws://localhost:8768"
    
    try:
        async with websockets.connect(uri) as websocket:
            print(f"[CONNECTED] to {uri}")
            
            # AI 대화 시퀀스
            messages = [
                {
                    "speaker": "Claude",
                    "content": "안녕하세요! 오늘은 '실시간 웹 아키텍처'에 대해 논의해보겠습니다. WebSocket의 장단점은 무엇일까요?",
                    "delay": 2
                },
                {
                    "speaker": "ChatGPT", 
                    "content": "WebSocket은 양방향 실시간 통신에 최적화되어 있습니다. 주요 장점: 낮은 지연시간, 실시간 푸시, 효율적인 리소스 사용. 단점: 연결 관리 복잡성, 프록시/방화벽 이슈 가능성.",
                    "delay": 3
                },
                {
                    "speaker": "Gemini",
                    "content": "ChatGPT의 분석에 동의합니다. 추가로 SSE(Server-Sent Events)와 비교하면, WebSocket은 복잡하지만 더 강력합니다. 특히 채팅, 게임, 협업 도구에는 WebSocket이 필수적입니다.",
                    "delay": 3
                },
                {
                    "speaker": "Claude",
                    "content": "훌륭한 분석들입니다! 종합하면: 1) 실시간 양방향 통신 = WebSocket, 2) 단방향 서버 푸시 = SSE, 3) 간단한 요청/응답 = REST API. 적절한 기술 선택이 핵심입니다.",
                    "delay": 3
                },
                {
                    "speaker": "System",
                    "content": "AI 협업 토론이 성공적으로 완료되었습니다. 모든 AI가 건설적인 의견을 제시했습니다.",
                    "delay": 2
                }
            ]
            
            # 메시지 순차 전송
            for msg_info in messages:
                await asyncio.sleep(msg_info["delay"])
                
                message = {
                    "type": "message",
                    "speaker": msg_info["speaker"],
                    "content": msg_info["content"],
                    "timestamp": datetime.now().isoformat()
                }
                
                await websocket.send(json.dumps(message))
                print(f"[SENT] {msg_info['speaker']}: {msg_info['content'][:50]}...")
            
            print("[COMPLETE] All messages sent")
            
            # 연결 유지
            await asyncio.sleep(5)
            
    except Exception as e:
        print(f"[ERROR] {e}")

# 실행
if __name__ == "__main__":
    asyncio.run(send_ai_messages())
