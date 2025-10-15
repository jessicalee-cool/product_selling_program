"""
API Key Test Script
사용자가 제공한 API 키 테스트
"""

import requests
import json
import sys

# UTF-8 설정
sys.stdout.reconfigure(encoding='utf-8')

API_KEY = "AIzaSyBA89701isuAeCJefYuAPjrKR5MKNAP-XA"

def test_gemini_api():
    """일반 Gemini API 테스트"""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={API_KEY}"
    
    data = {
        "contents": [{
            "parts": [{
                "text": "Hello! What is 1+1?"
            }]
        }]
    }
    
    try:
        response = requests.post(url, json=data)
        if response.status_code == 200:
            result = response.json()
            print("✅ Gemini API 작동!")
            print(f"응답: {result['candidates'][0]['content']['parts'][0]['text'][:100]}")
            return True
        else:
            print(f"❌ Gemini API 오류: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Gemini API 예외: {e}")
        return False

def test_vertex_api():
    """Vertex AI API 테스트"""
    project_id = "gen-lang-client-0595657543"
    url = f"https://us-central1-aiplatform.googleapis.com/v1/projects/{project_id}/locations/us-central1/publishers/google/models/gemini-pro:generateContent"
    
    headers = {
        'Content-Type': 'application/json',
        'x-goog-api-key': API_KEY
    }
    
    data = {
        "contents": [{
            "role": "user",
            "parts": [{
                "text": "Hello! What is 1+1?"
            }]
        }]
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        if response.status_code == 200:
            result = response.json()
            print("✅ Vertex AI API 작동!")
            print(f"응답: {result['candidates'][0]['content']['parts'][0]['text'][:100]}")
            return True
        else:
            print(f"❌ Vertex AI API 오류: {response.status_code}")
            print(f"상세: {response.text[:200]}")
            return False
    except Exception as e:
        print(f"❌ Vertex AI API 예외: {e}")
        return False

print("="*50)
print("🔑 API Key 테스트")
print(f"Key: {API_KEY[:20]}...")
print("="*50)

print("\n1. Gemini API 테스트...")
gemini_works = test_gemini_api()

print("\n2. Vertex AI API 테스트...")
vertex_works = test_vertex_api()

print("\n" + "="*50)
if gemini_works:
    print("✅ 이것은 일반 Gemini API 키입니다!")
    print("ZEN MCP에서 바로 사용 가능합니다.")
elif vertex_works:
    print("✅ 이것은 Vertex AI API 키입니다!")
    print("보안이 더 좋지만 ZEN MCP 수정이 필요할 수 있습니다.")
else:
    print("❌ API 키가 작동하지 않습니다.")
    print("키를 다시 확인해주세요.")
