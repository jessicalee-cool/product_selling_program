import asyncio
import json
from datetime import datetime

class LightweightMessageRelay:
    """초경량 메시지 릴레이 - 토큰 사용 최소화"""
    
    def __init__(self):
        self.message_queue = []
        self.responses = {}
        
    def send_to_chatgpt(self, message):
        """메시지만 전송 (DOM 스냅샷 없음)"""
        msg_id = datetime.now().isoformat()
        
        # 최소한의 정보만 저장
        self.message_queue.append({
            'id': msg_id,
            'to': 'chatgpt',
            'message': message,
            'timestamp': datetime.now()
        })
        
        # 사용자가 수동으로 ChatGPT에 복사-붙여넣기
        print(f"\n[복사해서 ChatGPT에 붙여넣기]")
        print(f"{message}")
        print(f"\n[응답 받으면 아래 명령 실행]")
        print(f"relay.add_response('{msg_id}', '응답내용')")
        
        return msg_id
    
    def add_response(self, msg_id, response):
        """응답 저장"""
        self.responses[msg_id] = {
            'response': response,
            'timestamp': datetime.now()
        }
        return "응답 저장됨"
    
    def get_conversation(self):
        """대화 내역 (최소 정보만)"""
        return {
            'messages': len(self.message_queue),
            'responses': len(self.responses),
            'total_chars': sum(len(m['message']) for m in self.message_queue)
        }

# 사용 예제
relay = LightweightMessageRelay()
