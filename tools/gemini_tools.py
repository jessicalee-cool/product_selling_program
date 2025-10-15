"""
구매대행분석 프로젝트용 Vertex AI (Gemini) 사용 스크립트
ZEN MCP 대신 직접 사용할 수 있는 간단한 도구
"""

import os
import sys
import json
from typing import Optional

# UTF-8 설정
sys.stdout.reconfigure(encoding='utf-8')

# 환경변수 설정
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = r"D:\구매대행분석\tools\제미나이 키\gen-lang-client-0595657543-1095fea9775b.json"
os.environ['GOOGLE_CLOUD_PROJECT'] = 'gen-lang-client-0595657543'

from vertexai.generative_models import GenerativeModel
import vertexai

# Vertex AI 초기화
vertexai.init(project='gen-lang-client-0595657543', location='us-central1')

def gemini_chat(prompt: str, model_name: str = 'gemini-2.5-flash'):
    """간단한 Gemini 대화 함수"""
    model = GenerativeModel(model_name)
    response = model.generate_content(prompt)
    return response.text

def gemini_analyze(code: str, task: str = 'review'):
    """코드 분석 함수"""
    tasks = {
        'review': "다음 코드를 리뷰하고 개선점을 제안해주세요:",
        'debug': "다음 코드의 버그를 찾아주세요:",
        'optimize': "다음 코드를 최적화해주세요:",
        'document': "다음 코드에 대한 문서를 작성해주세요:"
    }
    
    prompt = f"{tasks.get(task, tasks['review'])}\n\n```python\n{code}\n```"
    return gemini_chat(prompt, 'gemini-2.5-pro')

def gemini_plan(project_desc: str):
    """프로젝트 계획 수립"""
    prompt = f"""
    다음 프로젝트에 대한 상세한 실행 계획을 수립해주세요:
    
    {project_desc}
    
    포함 사항:
    1. 프로젝트 목표 및 범위
    2. 주요 단계별 작업
    3. 기술 스택 및 도구
    4. 위험 요소 및 대응 방안
    5. 성공 지표
    """
    return gemini_chat(prompt, 'gemini-2.5-pro')

# 테스트 실행
if __name__ == "__main__":
    print("="*50)
    print("🚀 구매대행분석 Vertex AI (Gemini) 도구")
    print("="*50)
    
    # 테스트 1: 간단한 대화
    print("\n📝 테스트 1: 간단한 대화")
    print("-"*30)
    response = gemini_chat("구매대행분석 프로젝트의 핵심 목표는 무엇인가요?")
    print(response[:200] + "...")
    
    # 테스트 2: 코드 리뷰
    print("\n🔍 테스트 2: 코드 리뷰")
    print("-"*30)
    sample_code = """
def collect_keyword_data(keyword):
    data = []
    for api in apis:
        result = api.search(keyword)
        data.append(result)
    return data
    """
    response = gemini_analyze(sample_code, 'review')
    print(response[:300] + "...")
    
    # 테스트 3: 프로젝트 계획
    print("\n📋 테스트 3: 프로젝트 계획")
    print("-"*30)
    response = gemini_plan("구매대행분석 시스템의 키워드 확산 로직 구현")
    print(response[:300] + "...")
    
    print("\n" + "="*50)
    print("✅ 모든 테스트 완료!")
    print("구매대행분석 프로젝트에서 이 스크립트를 활용하세요.")
