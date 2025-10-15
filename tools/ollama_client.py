import requests
import json

class OllamaClient:
    """로컬 LLM (Ollama) 클라이언트 - 토큰 비용 없음!"""
    
    def __init__(self, base_url="http://localhost:11434"):
        self.base_url = base_url
        
    def install_instructions(self):
        """Ollama 설치 방법"""
        print("""
        === Ollama 설치 방법 (Windows) ===
        
        1. https://ollama.ai/download 접속
        2. Windows 버전 다운로드
        3. 설치 후 CMD에서:
           ollama pull llama2  # 7B 모델
           ollama pull mistral # 더 빠른 모델
           ollama pull qwen2.5 # 한국어 잘함
        
        4. 테스트:
           ollama run qwen2.5
        """)
    
    def chat(self, message, model="qwen2.5"):
        """로컬 LLM과 대화"""
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": message,
                    "stream": False
                }
            )
            
            if response.status_code == 200:
                return response.json()['response']
            else:
                return f"Error: {response.status_code}"
                
        except requests.exceptions.ConnectionError:
            return "Ollama가 실행되지 않았습니다. 먼저 Ollama를 설치하고 실행하세요."
    
    def list_models(self):
        """설치된 모델 목록"""
        try:
            response = requests.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                models = response.json()['models']
                return [m['name'] for m in models]
            return []
        except:
            return []

# 사용 예제
if __name__ == "__main__":
    ollama = OllamaClient()
    
    # 설치 안내
    ollama.install_instructions()
    
    # 대화 테스트
    response = ollama.chat("안녕하세요! 2+2는?")
    print(f"응답: {response}")
