"""
Vertex AI API Key 테스트
Google Cloud에서 생성한 API 키로 Vertex AI 접근
"""

import requests
import json
import sys

# UTF-8 설정
sys.stdout.reconfigure(encoding='utf-8')

def test_vertex_api_key(api_key, project_id='gen-lang-client-0595657543'):
    """Vertex AI API 키 테스트"""
    
    # Vertex AI REST API 엔드포인트
    url = f"https://us-central1-aiplatform.googleapis.com/v1/projects/{project_id}/locations/us-central1/publishers/google/models/gemini-2.5-flash:generateContent"
    
    # 헤더에 API 키 포함
    headers = {
        'Content-Type': 'application/json',
        'x-goog-api-key': api_key  # API 키 사용
    }
    
    # 요청 본문
    data = {
        "contents": [{
            "role": "user",
            "parts": [{
                "text": "Hello! What is 1+1?"
            }]
        }],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 100
        }
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ API 키 작동 확인!")
            print(f"응답: {result['candidates'][0]['content']['parts'][0]['text']}")
            return True
        else:
            print(f"❌ 오류: {response.status_code}")
            print(f"내용: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 예외 발생: {e}")
        return False

# 사용 예시
if __name__ == "__main__":
    print("="*50)
    print("Vertex AI API Key 테스트")
    print("="*50)
    print("\nGoogle Cloud Console에서 API 키를 생성하세요:")
    print("1. https://console.cloud.google.com 접속")
    print("2. APIs & Services → Credentials")
    print("3. '+ CREATE CREDENTIALS' → 'API key'")
    print("4. 생성된 키 복사")
    print("\n그 후 이 스크립트를 실행:")
    print("python test_vertex_api_key.py YOUR_API_KEY")
    
    import sys
    if len(sys.argv) > 1:
        api_key = sys.argv[1]
        print(f"\n테스트 중...")
        test_vertex_api_key(api_key)
    else:
        print("\n사용법: python test_vertex_api_key.py YOUR_API_KEY")
