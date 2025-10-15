"""
Google Gemini API 실제 모델 확인
"""

import requests
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

API_KEY = "AIzaSyBA89701isuAeCJefYuAPjrKR5MKNAP-XA"

def check_all_models():
    """사용 가능한 모든 모델 확인"""
    
    # 모델 목록 조회
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={API_KEY}"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            
            print("="*60)
            print("📋 Google API에서 사용 가능한 Gemini 모델")
            print("="*60)
            
            if 'models' in data:
                for model in data['models']:
                    name = model.get('name', 'Unknown')
                    display_name = model.get('displayName', '')
                    description = model.get('description', '')[:100]
                    
                    # 버전 추출
                    if 'gemini' in name.lower():
                        print(f"\n✅ {name}")
                        print(f"   이름: {display_name}")
                        print(f"   설명: {description}")
                        
                        # 지원 기능
                        methods = model.get('supportedGenerationMethods', [])
                        if methods:
                            print(f"   기능: {', '.join(methods)}")
            
            return data
        else:
            print(f"❌ API 오류: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ 예외: {e}")
        return None

def test_model_versions():
    """다양한 버전 테스트"""
    
    test_versions = [
        "gemini-2.5-flash",
        "gemini-2.5-pro", 
        "gemini-2.0-flash",
        "gemini-1.5-flash",
        "gemini-1.5-pro",
        "gemini-pro",
        "gemini-pro-vision"
    ]
    
    print("\n" + "="*60)
    print("🧪 모델 버전별 테스트")
    print("="*60)
    
    working_models = []
    
    for model in test_versions:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={API_KEY}"
        
        data = {
            "contents": [{
                "parts": [{
                    "text": "Say 'OK' if you work"
                }]
            }]
        }
        
        try:
            response = requests.post(url, json=data, timeout=5)
            if response.status_code == 200:
                print(f"✅ {model}: 작동")
                working_models.append(model)
            elif response.status_code == 404:
                print(f"❌ {model}: 모델 없음")
            else:
                print(f"⚠️ {model}: 오류 {response.status_code}")
        except Exception as e:
            print(f"❌ {model}: 예외 발생")
    
    return working_models

# 실행
print("🔍 Gemini API 모델 확인 중...\n")

# 1. 전체 모델 목록
all_models = check_all_models()

# 2. 버전별 테스트
working = test_model_versions()

print("\n" + "="*60)
print("📊 결과 요약")
print("="*60)
print(f"✅ 작동하는 모델: {', '.join(working) if working else '없음'}")

if working:
    latest = None
    for model in ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.0-flash"]:
        if model in working:
            latest = model
            break
    
    if latest:
        print(f"🎯 최신 버전: {latest}")
    else:
        print("⚠️ 2.x 버전을 사용할 수 없습니다. 1.5 버전만 사용 가능합니다.")
