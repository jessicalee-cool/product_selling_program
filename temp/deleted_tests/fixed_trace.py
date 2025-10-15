import sys
import os

# Add both src and root directory to Python path
project_root = r'D:\구매대행분석'
src_path = os.path.join(project_root, 'src')
sys.path.insert(0, project_root)
sys.path.insert(0, src_path)

print("="*60)
print("enable_ingredient_expansion tracking started")
print("="*60)

# Check Python path
print("Python path:")
for i, path in enumerate(sys.path[:5]):
    print(f"  {i}: {path}")

try:
    # Change working directory
    os.chdir(src_path)
    print(f"Working directory: {os.getcwd()}")
    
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
    print(f"\n3. Testing keyword: {keyword}")
    
    keyword_type = keyword_utils.get_keyword_type(keyword)
    is_ingredient = keyword_utils.is_ingredient_keyword(keyword)
    
    print(f"   keyword_type: {keyword_type}")
    print(f"   is_ingredient: {is_ingredient}")
    
    if is_ingredient:
        print("\n4. Ingredient keyword confirmed - initializing collector...")
        collector = NaverBaseCollector()
        print("SUCCESS: Collector initialized")
        
        print("\n5. Testing search_options generation...")
        search_options = collector._optimize_search_options(keyword, {})
        
        print("Generated search_options:")
        for key, value in search_options.items():
            print(f"   {key}: {value}")
            
        # Check enable_ingredient_expansion
        if 'enable_ingredient_expansion' in search_options:
            print(f"SUCCESS: enable_ingredient_expansion found: {search_options['enable_ingredient_expansion']}")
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
