import sys
import os

# Add both src and root directory to Python path
project_root = r'D:\구매대행분석'
src_path = os.path.join(project_root, 'src')
sys.path.insert(0, project_root)
sys.path.insert(0, src_path)

print("="*60)
print("TREND API INTERNAL PROCESSING TRACKING")
print("="*60)

try:
    # Change working directory
    os.chdir(src_path)
    
    # Import Trend API
    print("\n1. Importing Trend API...")
    from collectors.base_collectors.naver.modules.apis.naver_trend_api import NaverTrendAPI
    
    # Store original methods
    original_search_trend = NaverTrendAPI.search_trend
    original_collect_data = NaverTrendAPI.collect_data
    
    def traced_search_trend(self, keywords, search_options=None, **kwargs):
        print(f"\n*** TREND API search_trend CALLED ***")
        print(f"Keywords: {keywords}")
        print(f"Search options type: {type(search_options)}")
        
        if search_options:
            print("Search options in search_trend:")
            for key, value in search_options.items():
                print(f"   {key}: {value}")
                
            if 'enable_ingredient_expansion' in search_options:
                print(f"*** search_trend: FOUND enable_ingredient_expansion: {search_options['enable_ingredient_expansion']} ***")
            else:
                print("*** search_trend: enable_ingredient_expansion MISSING! ***")
        else:
            print("*** search_trend: search_options is None! ***")
            
        print("*** Calling original search_trend ***")
        result = original_search_trend(self, keywords, search_options, **kwargs)
        print(f"*** search_trend completed ***")
        return result
    
    def traced_collect_data(self, keywords, search_options=None, params=None, **kwargs):
        print(f"\n*** TREND API collect_data CALLED ***")
        print(f"Keywords: {keywords}")
        print(f"Search options type: {type(search_options)}")
        print(f"Params type: {type(params)}")
        
        if search_options:
            print("Search options in collect_data:")
            for key, value in search_options.items():
                print(f"   {key}: {value}")
                
            if 'enable_ingredient_expansion' in search_options:
                print(f"*** collect_data: FOUND enable_ingredient_expansion: {search_options['enable_ingredient_expansion']} ***")
                
                # This is where 625 fix should trigger
                print("*** 625 FIX CHECKPOINT: Checking 824-828 line condition ***")
                condition1 = search_options and search_options.get('expanded_keywords')
                condition2 = params and params.get('expanded_keywords') if params else False
                condition3 = search_options and search_options.get('enable_ingredient_expansion')
                
                print(f"   Condition 1 (expanded_keywords in search_options): {condition1}")
                print(f"   Condition 2 (expanded_keywords in params): {condition2}")
                print(f"   Condition 3 (enable_ingredient_expansion): {condition3}")
                
                overall_condition = condition1 or condition2 or condition3
                print(f"   Overall condition result: {overall_condition}")
                
                if overall_condition:
                    print("*** 625 FIX SHOULD TRIGGER: search_trend delegation expected ***")
                else:
                    print("*** 625 FIX NOT TRIGGERED: condition failed ***")
                    
            else:
                print("*** collect_data: enable_ingredient_expansion MISSING! ***")
        else:
            print("*** collect_data: search_options is None! ***")
            
        if params:
            print("Params in collect_data:")
            for key, value in params.items():
                print(f"   {key}: {value}")
        else:
            print("*** collect_data: params is None ***")
            
        print("*** Calling original collect_data ***")
        result = original_collect_data(self, keywords, search_options, params, **kwargs)
        print(f"*** collect_data completed ***")
        return result
    
    # Patch the methods
    NaverTrendAPI.search_trend = traced_search_trend
    NaverTrendAPI.collect_data = traced_collect_data
    print("SUCCESS: Trend API patched for internal tracing")
    
    # Now run the collection
    print("\n2. Running collection with patched Trend API...")
    
    from collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector
    collector = NaverBaseCollector()
    
    keyword = "화장품성분"
    print(f"\n3. Collecting data for: {keyword}")
    
    result = collector.collect_by_keyword(keyword)
    
    print("\n4. Collection completed - final analysis...")
    
    if result and 'trend' in result.get('results', {}):
        trend_data = result['results']['trend']
        keywordGroups_count = len(trend_data.get('keywordGroups', []))
        
        print(f"Final keywordGroups count: {keywordGroups_count}")
        
        if keywordGroups_count == 0:
            print("*** PROBLEM CONFIRMED: 625 fix is not working properly ***")
        else:
            print("*** SUCCESS: 625 fix is working ***")
    
except Exception as e:
    print(f"ERROR: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("TREND API INTERNAL TRACKING COMPLETED")
print("="*60)
