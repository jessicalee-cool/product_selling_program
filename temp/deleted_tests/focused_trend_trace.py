import sys
import os

# Add both src and root directory to Python path
project_root = r'D:\구매대행분석'
src_path = os.path.join(project_root, 'src')
sys.path.insert(0, project_root)
sys.path.insert(0, src_path)

print("="*60)
print("FOCUSED TREND API 625 FIX TRACKING")
print("="*60)

try:
    os.chdir(src_path)
    
    # Import Trend API
    from collectors.base_collectors.naver.modules.apis.naver_trend_api import NaverTrendAPI
    
    # Store original collect_data method
    original_collect_data = NaverTrendAPI.collect_data
    
    def traced_collect_data(self, keywords, search_options=None, params=None, **kwargs):
        print(f"\n=== COLLECT_DATA CALLED ===")
        print(f"Keywords: {keywords}")
        
        # Check 625 fix condition
        if search_options:
            enable_ingredient = search_options.get('enable_ingredient_expansion', False)
            print(f"enable_ingredient_expansion: {enable_ingredient}")
            
            if enable_ingredient:
                print("*** 625 FIX CHECKPOINT ***")
                
                # Check the exact condition from 625 fix
                condition1 = search_options and search_options.get('expanded_keywords')
                condition2 = params and params.get('expanded_keywords') if params else False
                condition3 = search_options and search_options.get('enable_ingredient_expansion')
                
                print(f"Condition 1 (expanded_keywords): {condition1}")
                print(f"Condition 2 (params expanded_keywords): {condition2}")
                print(f"Condition 3 (enable_ingredient_expansion): {condition3}")
                
                overall = condition1 or condition2 or condition3
                print(f"Overall condition: {overall}")
                
                if overall:
                    print("*** 625 FIX SHOULD DELEGATE TO search_trend ***")
                    print("*** IF THIS DOESN'T HAPPEN, 625 FIX IS BROKEN ***")
                else:
                    print("*** 625 FIX CONDITION NOT MET ***")
        else:
            print("search_options is None")
            
        # Call original and return
        return original_collect_data(self, keywords, search_options, params, **kwargs)
    
    # Patch only collect_data
    NaverTrendAPI.collect_data = traced_collect_data
    
    # Test directly with API Manager
    print("\n1. Testing direct API Manager call...")
    
    from collectors.base_collectors.naver.modules.apis.naver_api_manager import NaverAPIManager
    
    # Create API manager instance
    api_manager = NaverAPIManager()
    
    # Create search options like Base Collector does
    search_options = {
        'category_id': None,
        'category_name': None,
        'category_confidence': 0.0,
        'enable_ingredient_expansion': True
    }
    
    print(f"\n2. Calling API Manager directly...")
    print(f"Service: trend")
    print(f"Query: 화장품성분")
    print(f"Search options: {search_options}")
    
    # Direct call to API Manager
    result = api_manager.search('trend', '화장품성분', search_options)
    
    print(f"\n3. Direct call result...")
    if result:
        keywordGroups_count = len(result.get('keywordGroups', []))
        print(f"keywordGroups count: {keywordGroups_count}")
        
        if keywordGroups_count == 0:
            print("*** PROBLEM: Direct call also fails ***")
        else:
            print("*** SUCCESS: Direct call works ***")
    else:
        print("*** ERROR: No result returned ***")
    
except Exception as e:
    print(f"ERROR: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("FOCUSED TRACKING COMPLETED")
print("="*60)
