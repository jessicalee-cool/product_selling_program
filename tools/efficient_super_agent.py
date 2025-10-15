"""
슈퍼에이전트5 - 효율적인 AI 협업 시스템

토큰 사용 최소화 전략:
1. Gemini: 메인 작업 (무료 티어 활용)
2. Claude: 컨트롤러 및 복잡한 분석
3. ChatGPT: 특별한 경우만 수동 사용
4. 로컬 LLM: 반복 작업용
"""

class EfficientSuperAgent:
    def __init__(self):
        self.primary_ai = "gemini"  # 주력 AI
        self.controller = "claude"   # 현재 실행 중
        
    def process_task(self, task):
        """작업 처리 - 토큰 최적화"""
        
        # 1. 간단한 작업 -> 로컬 LLM
        if self.is_simple_task(task):
            return self.use_local_llm(task)
        
        # 2. 일반 작업 -> Gemini
        elif self.is_normal_task(task):
            return self.use_gemini(task)
        
        # 3. 복잡한 작업 -> Claude가 판단
        else:
            return self.use_claude_controller(task)
    
    def is_simple_task(self, task):
        """간단한 작업 판별"""
        simple_keywords = ['계산', '번역', '요약', '정리']
        return any(keyword in task for keyword in simple_keywords)
    
    def is_normal_task(self, task):
        """일반 작업 판별"""
        return len(task) < 500  # 짧은 요청
    
    def use_local_llm(self, task):
        """로컬 LLM 사용 (토큰 비용 0)"""
        # Ollama 사용
        return f"[로컬 처리] {task}"
    
    def use_gemini(self, task):
        """Gemini 사용 (효율적)"""
        # ZEN MCP 사용
        from zen import chat
        return chat(task)
    
    def use_claude_controller(self, task):
        """Claude 컨트롤러"""
        # 현재 실행 중인 Claude가 처리
        return f"[Claude 처리] {task}"

# 실제 구현
agent = EfficientSuperAgent()

# 예제 작업들
tasks = [
    "2+2 계산해줘",  # -> 로컬 LLM
    "오늘 날씨 알려줘",  # -> Gemini
    "복잡한 시스템 설계를 도와줘"  # -> Claude
]

for task in tasks:
    result = agent.process_task(task)
    print(f"작업: {task}")
    print(f"결과: {result}\n")
