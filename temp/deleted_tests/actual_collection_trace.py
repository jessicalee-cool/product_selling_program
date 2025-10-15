import sys
import os

# Add both src and root directory to Python path
project_root = r'D:\구매대행분석'
src_path = os.path.join(project_root, 'src')
sys.path.insert(0, project_root)
sys.path.insert(0, src_path)

print("="*60)
print("ACTUAL COLLECTION PROCESS TRACKING")
print("="*60)

try:
    # Change working directory
    os.chdir(src_path)
    print(f"Working directory: {os.getcwd()}")
    
    # Base Collector import and init
    print("\n1. Base Collector setup...")
    from collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector
    collector = NaverBaseCollector()
    print("SUCCESS: Collector initialized")
    
    # Test keyword
    keyword = "화장품성분"
    print(f"\n2. Testing ACTUAL collection with keyword: {keyword}")
    
    # Hook into the actual collection process
    print("\n3. Starting collect_by_keyword...")
    print("   This will trace the REAL flow that causes the problem")
    
    # We'll catch any issues during actual collection
    try:
        result = collector.collect_by_keyword(keyword)
        
        print("\n4. Collection completed - analyzing results...")
        
        if result:
            # Check if trend data exists and has content
            if 'trend' in result.get('results', {}):
                trend_data = result['results']['trend']
                
                print("TREND MODULE RESULTS:")
                print(f"   keywordGroups count: {len(trend_data.get('keywordGroups', []))}")
                print(f"   results count: {len(trend_data.get('results', []))}")
                
                # Check expansion info
                expansion_info = trend_data.get('expansion_info', {})
                if expansion_info:
                    print("EXPANSION INFO:")
                    for key, value in expansion_info.items():
                        print(f"   {key}: {value}")
                else:
                    print("ERROR: No expansion_info found!")
                
                # If keywordGroups is empty, that's our problem
                if len(trend_data.get('keywordGroups', [])) == 0:
                    print("\nPROBLEM CONFIRMED: keywordGroups is empty!")
                    print("This means enable_ingredient_expansion was NOT processed by Trend API")
                else:
                    print("\nSUCCESS: keywordGroups has data")
                    
            else:
                print("ERROR: No trend results found")
                
        else:
            print("ERROR: No results returned from collection")
            
    except Exception as collection_error:
        print(f"ERROR during collection: {str(collection_error)}")
        import traceback
        traceback.print_exc()
    
    # Now let's trace the specific path to API Manager
    print("\n5. Tracing API Manager call path...")
    
    # Check if we can access the API manager directly
    api_manager = collector.api_manager
    print(f"API Manager available: {api_manager is not None}")
    
    if api_manager:
        print("API Manager modules:")
        for module_name in api_manager.available_modules:
            print(f"   {module_name}")
            
except Exception as e:
    print(f"CRITICAL ERROR: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("ACTUAL COLLECTION TRACKING COMPLETED")
print("="*60)
