"""
GitHub에서 검증된 revChatGPT 라이브러리 사용
https://github.com/acheong08/ChatGPT
"""

from revChatGPT.V1 import Chatbot
import json

class GitHubChatGPT:
    """GitHub의 검증된 ChatGPT 솔루션 활용"""
    
    def __init__(self):
        # config.json 파일 필요
        self.config = {
            "email": "your_email@example.com",
            "password": "your_password",
            # 또는 access_token 사용
            # "access_token": "your_access_token"
        }
        
    def setup_access_token(self):
        """
        Access Token 얻는 방법:
        1. https://chat.openai.com/chat 로그인
        2. F12 개발자 도구 열기
        3. Application → Cookies → https://chat.openai.com
        4. __Secure-next-auth.session-token 값 복사
        """
        print("""
        === Access Token 설정 방법 ===
        
        1. ChatGPT 웹사이트 로그인
        2. F12 (개발자 도구)
        3. Application 탭
        4. Cookies → chat.openai.com
        5. '__Secure-next-auth.session-token' 복사
        
        이 토큰을 config.json에 저장:
        {
            "access_token": "복사한_토큰_여기에"
        }
        """)
    
    def connect(self):
        """ChatGPT 연결"""
        try:
            # config.json 파일 읽기
            with open('chatgpt_config.json', 'r') as f:
                config = json.load(f)
            
            # Chatbot 초기화
            self.chatbot = Chatbot(config=config)
            print("[OK] ChatGPT 연결 성공")
            return True
            
        except FileNotFoundError:
            print("[ERROR] chatgpt_config.json 파일이 없습니다")
            self.setup_access_token()
            return False
        except Exception as e:
            print(f"[ERROR] 연결 실패: {e}")
            return False
    
    def chat(self, message):
        """대화하기"""
        try:
            print(f"\n[전송] {message}")
            
            # 대화 진행
            response = ""
            for data in self.chatbot.ask(message):
                response = data["message"]
            
            print(f"[응답] {response}")
            return response
            
        except Exception as e:
            print(f"[ERROR] 대화 실패: {e}")
            return None
    
    def reset_conversation(self):
        """대화 초기화"""
        self.chatbot.reset_chat()
        print("[OK] 대화 초기화됨")

# 사용 예제
if __name__ == "__main__":
    # 1. 먼저 설치: pip install revChatGPT
    
    # 2. chatgpt_config.json 파일 생성
    sample_config = {
        "access_token": "여기에_토큰_붙여넣기"
    }
    
    # 3. 사용
    bot = GitHubChatGPT()
    if bot.connect():
        response = bot.chat("안녕하세요! 오늘 날씨 어때요?")
        print(f"ChatGPT: {response}")
