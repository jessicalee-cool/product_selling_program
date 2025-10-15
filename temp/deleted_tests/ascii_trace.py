import sys
import os
sys.path.append(r'D:\구매대행분석\src')

print("="*60)
print("enable_ingredient_expansion tracking started")
print("="*60)

try:
    # Base Collector import test
    print("\n1. Base Collector import test...")
    from collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector
    print("SUCCESS: NaverBaseCollector imported")
    
    # Keyword utility test
    print("\n2. Keyword utility test...")
    from collectors.base_collectors.naver.utils.naver_keyword_utils import NaverKeywordUtils
    keyword_utils = NaverKeywordUtils()
    print("SUCCESS: NaverKeywordUtils imported")
    
    # Test keyword analysis
    keyword = "화장품성분"
    keyword_type = keyword_utils.get_keyword_type(keyword)
    is_ingredient = keyword_utils.is_ingredient_keyword(keyword)
    
    print(f"\n3. Keyword analysis result:")
    print(f"   keyword: {keyword}")
    print(f"   type: {keyword_type}")
    print(f"   is_ingredient: {is_ingredient}")
    
    if is_ingredient:
        print("\n4. Ingredient keyword confirmed - initializing collector...")
        collector = NaverBaseCollector()
        print("SUCCESS: Collector initialized")
        
        print("\n5. Testing search_options generation...")
        # Test _optimize_search_options call
        search_options = collector._optimize_search_options(keyword, {})
        
        print(f"Generated search_options:")
        for key, value in search_options.items():
            print(f"   {key}: {value}")
            
        # Check enable_ingredient_expansion
        if 'enable_ingredient_expansion' in search_options:
            print(f"SUCCESS: enable_ingredient_expansion: {search_options['enable_ingredient_expansion']}")
        else:
            print("ERROR: enable_ingredient_expansion MISSING!")
            
    else:
        print("ERROR: Not recognized as ingredient keyword")
        
except Exception as e:
    print(f"ERROR occurred: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("Basic tracking completed")
print("="*60)
