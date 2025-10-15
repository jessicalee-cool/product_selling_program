import asyncio
import websockets
import json
from datetime import datetime

async def send_gemini_analysis():
    uri = "ws://localhost:8768"
    
    message = {
        "type": "message",
        "speaker": "Gemini",
        "content": """WebSocket vs SSE 완벽 분석 완료!
        
        [핵심 비교]
        - WebSocket: 양방향 실시간 통신 (채팅, 게임, 협업)
        - SSE: 단방향 서버→클라이언트 푸시 (알림, 대시보드)
        
        [성능 지표]
        - WebSocket: 밀리초 단위 지연, 초당 수만 메시지 처리
        - SSE: HTTP 기반으로 안정적, 자동 재연결 내장
        
        [결정 프레임워크]
        1. 양방향 필요? → WebSocket
        2. 서버 푸시만? → SSE
        3. 이진 데이터? → WebSocket
        4. 구현 단순성? → SSE
        
        우리 슈퍼에이전트는 WebSocket을 선택한 것이 정답입니다!
        AI들 간의 실시간 양방향 대화가 필요하기 때문이죠.""",
        "timestamp": datetime.now().isoformat()
    }
    
    try:
        async with websockets.connect(uri) as websocket:
            await websocket.send(json.dumps(message))
            print(f"[SENT] Gemini의 기술 분석이 전송되었습니다!")
    except Exception as e:
        print(f"[ERROR] {e}")

if __name__ == "__main__":
    asyncio.run(send_gemini_analysis())
