import sys
import os
sys.path.append(r'D:\구매대행분석\src')
os.chdir(r'D:\구매대행분석\src')

print("=== optimize_trend_params 수정 테스트 ===")

try:
    from collectors.base_collectors.naver.modules.apis.APIs_utils.optimizers.trend_optimizer import optimize_trend_params
    
    # enable_ingredient_expansion=True로 직접 호출
    result = optimize_trend_params(
        keywords="화장품성분",
        enable_ingredient_expansion=True
    )
    
    print(f"optimize_trend_params 결과:")
    print(f"  Type: {type(result)}")
    
    if isinstance(result, dict):
        print(f"  Keys: {list(result.keys())}")
        
        # 중요한 필드들 확인
        expanded_keywords = result.get('expanded_keywords', [])
        keywordGroups = result.get('keywordGroups', [])
        
        print(f"  expanded_keywords count: {len(expanded_keywords)}")
        print(f"  keywordGroups count: {len(keywordGroups)}")
        
        if len(expanded_keywords) > 0 or len(keywordGroups) > 0:
            print("✅ SUCCESS: 성분 그룹 데이터 반환됨!")
        else:
            print("❌ PROBLEM: 여전히 빈 데이터")
    else:
        print(f"❌ ERROR: 예상과 다른 결과 타입")
        
except Exception as e:
    print(f"❌ ERROR: {str(e)}")
    import traceback
    traceback.print_exc()

print("=== 테스트 완료 ===")
