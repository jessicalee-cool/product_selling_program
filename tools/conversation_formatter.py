"""
AI 대화 포맷터 - 실제 대화처럼 보이게 하는 도구
"""

class ConversationFormatter:
    def __init__(self):
        self.conversation_log = []
    
    def add_message(self, speaker, message):
        """대화 추가"""
        formatted = f"""
{'='*60}
🤖 {speaker}
{'='*60}
{message}
{'='*60}
        """
        print(formatted)
        self.conversation_log.append({
            'speaker': speaker,
            'message': message
        })
        return formatted
    
    def show_conversation(self):
        """전체 대화 표시"""
        print("\n📊 AI 협업 대화 내역")
        print("="*70)
        for entry in self.conversation_log:
            print(f"[{entry['speaker']}]: {entry['message'][:100]}...")
        print("="*70)

# 사용 예시
formatter = ConversationFormatter()
