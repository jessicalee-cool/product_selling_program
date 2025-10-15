"""
General Tech Discussion Display
일반 기술 주제로 AI 협업 시각화
"""
import time
from datetime import datetime

class TechDiscussionDisplay:
    def __init__(self):
        self.participants = {
            'Claude': '[Claude]',
            'ChatGPT': '[GPT]', 
            'Gemini': '[Gemini]'
        }
        
    def display_message(self, speaker, message):
        """AI 메시지 표시"""
        print(f"\n{'='*60}")
        print(f"{self.participants[speaker]} {datetime.now().strftime('%H:%M:%S')}")
        print(f"{'-'*60}")
        print(message)
        print(f"{'='*60}")
        
    def start_discussion(self, topic):
        """일반 기술 주제 토론 시작"""
        print(f"\n{'#'*60}")
        print(f"# AI COLLABORATION ON: {topic}")
        print(f"{'#'*60}")
        
        # Claude 시작
        self.display_message(
            'Claude',
            f"Let's discuss {topic}. This is a general technical topic.\n"
            f"ChatGPT and Gemini, what are your thoughts?"
        )
        
        return topic

# 실행
if __name__ == "__main__":
    display = TechDiscussionDisplay()
    
    # 일반 기술 주제들
    topics = [
        "WebSocket vs REST API",
        "React State Management",
        "Python Async Programming",
        "Database Indexing Strategies"
    ]
    
    print("\nAVAILABLE TOPICS (General Tech Only):")
    for i, topic in enumerate(topics, 1):
        print(f"{i}. {topic}")
