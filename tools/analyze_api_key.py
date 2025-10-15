"""
API Key 상세 분석
키의 출처와 권한 확인
"""

import requests
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

API_KEY = "AIzaSyBA89701isuAeCJefYuAPjrKR5MKNAP-XA"

def check_google_services():
    """다양한 Google 서비스 확인"""
    
    services = {
        "Maps API": f"https://maps.googleapis.com/maps/api/geocode/json?address=test&key={API_KEY}",
        "YouTube API": f"https://www.googleapis.com/youtube/v3/search?part=snippet&q=test&key={API_KEY}",
        "Custom Search": f"https://www.googleapis.com/customsearch/v1?q=test&key={API_KEY}",
        "Gemini API (v1)": f"https://generativelanguage.googleapis.com/v1/models?key={API_KEY}",
        "Gemini API (v1beta)": f"https://generativelanguage.googleapis.com/v1beta/models?key={API_KEY}",
    }
    
    print("="*50)
    print("🔍 API 키 서비스 확인")
    print(f"키: {API_KEY[:20]}...")
    print("="*50)
    
    working_services = []
    
    for service, url in services.items():
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"✅ {service}: 작동")
                working_services.append(service)
            elif response.status_code == 403:
                print(f"🔒 {service}: 권한 없음")
            elif response.status_code == 400:
                print(f"⚠️ {service}: 잘못된 요청")
            else:
                print(f"❌ {service}: {response.status_code}")
        except Exception as e:
            print(f"❌ {service}: 오류 - {str(e)[:50]}")
    
    return working_services

def check_api_key_info():
    """API 키 정보 확인"""
    # Google API 키 정보 확인 (제한적)
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={API_KEY}"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            print("\n📋 사용 가능한 모델:")
            if 'models' in data:
                for model in data['models'][:5]:  # 처음 5개만
                    print(f"  - {model.get('name', 'Unknown')}")
            return True
        else:
            print(f"\n❌ 모델 목록 조회 실패: {response.status_code}")
            return False
    except Exception as e:
        print(f"\n❌ 예외 발생: {e}")
        return False

# 실행
working = check_google_services()

if working:
    print(f"\n✅ 작동하는 서비스: {', '.join(working)}")
    check_api_key_info()
    
    if "Gemini API (v1beta)" in working:
        print("\n🎯 결론: 이 키는 Gemini API를 위한 키입니다!")
        print("출처 가능성:")
        print("1. Google Cloud Console의 API 키")
        print("2. Firebase 프로젝트의 Web API 키")
        print("3. 이전에 생성한 Google API 키")
else:
    print("\n❌ 작동하는 서비스가 없습니다.")
