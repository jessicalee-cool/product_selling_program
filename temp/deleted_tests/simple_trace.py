import sys
import os
sys.path.append(r'D:\구매대행분석\src')

print("="*60)
print("🔍 enable_ingredient_expansion 전달 과정 추적 시작")
print("="*60)

try:
    # Base Collector 임포트 테스트
    print("\n1️⃣ Base Collector 임포트 테스트...")
    from collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector
    print("✅ NaverBaseCollector 임포트 성공")
    
    # 키워드 유틸리티 테스트
    print("\n2️⃣ 키워드 유틸리티 테스트...")
    from collectors.base_collectors.naver.utils.naver_keyword_utils import NaverKeywordUtils
    keyword_utils = NaverKeywordUtils()
    print("✅ NaverKeywordUtils 임포트 성공")
    
    # 화장품성분 키워드 테스트
    keyword = "화장품성분"
    keyword_type = keyword_utils.get_keyword_type(keyword)
    is_ingredient = keyword_utils.is_ingredient_keyword(keyword)
    
    print(f"\n3️⃣ 키워드 분석 결과:")
    print(f"   키워드: {keyword}")
    print(f"   타입: {keyword_type}")
    print(f"   성분확산: {is_ingredient}")
    
    if is_ingredient:
        print("\n4️⃣ 성분확산 키워드 확인됨 - 수집기 초기화...")
        collector = NaverBaseCollector()
        print("✅ 수집기 초기화 성공")
        
        print("\n5️⃣ search_options 생성 테스트...")
        # 실제 _optimize_search_options 호출 테스트
        search_options = collector._optimize_search_options(keyword, {})
        
        print(f"📋 생성된 search_options:")
        for key, value in search_options.items():
            print(f"   {key}: {value}")
            
        # enable_ingredient_expansion 확인
        if 'enable_ingredient_expansion' in search_options:
            print(f"✅ enable_ingredient_expansion: {search_options['enable_ingredient_expansion']}")
        else:
            print("❌ enable_ingredient_expansion 누락!")
            
    else:
        print("❌ 성분확산 키워드로 인식되지 않음")
        
except Exception as e:
    print(f"❌ 오류 발생: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("🔍 기본 추적 완료")
print("="*60)
