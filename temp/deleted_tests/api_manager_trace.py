import sys
import os

# Add both src and root directory to Python path
project_root = r'D:\구매대행분석'
src_path = os.path.join(project_root, 'src')
sys.path.insert(0, project_root)
sys.path.insert(0, src_path)

print("="*60)
print("API MANAGER CALL PATH TRACKING")
print("="*60)

try:
    # Change working directory
    os.chdir(src_path)
    
    # Import and patch API Manager to trace calls
    print("\n1. Importing and patching API Manager...")
    
    from collectors.base_collectors.naver.modules.apis.naver_api_manager import NaverAPIManager
    
    # Store original search method
    original_search = NaverAPIManager.search
    
    def traced_search(self, service, query, search_options=None, **kwargs):
        print(f"\n*** API MANAGER SEARCH CALLED ***")
        print(f"Service: {service}")
        print(f"Query: {query}")
        print(f"Search options type: {type(search_options)}")
        
        if search_options:
            print("Search options content:")
            for key, value in search_options.items():
                print(f"   {key}: {value}")
                
            # Check specifically for enable_ingredient_expansion
            if 'enable_ingredient_expansion' in search_options:
                print(f"*** FOUND enable_ingredient_expansion: {search_options['enable_ingredient_expansion']} ***")
            else:
                print("*** enable_ingredient_expansion MISSING from search_options! ***")
        else:
            print("*** search_options is None! ***")
            
        print("*** Calling original search method ***")
        result = original_search(self, service, query, search_options, **kwargs)
        
        print(f"*** Search completed for service: {service} ***")
        return result
    
    # Patch the method
    NaverAPIManager.search = traced_search
    print("SUCCESS: API Manager patched for tracing")
    
    # Now run the collection
    print("\n2. Running collection with patched API Manager...")
    
    from collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector
    collector = NaverBaseCollector()
    
    keyword = "화장품성분"
    print(f"\n3. Collecting data for: {keyword}")
    
    result = collector.collect_by_keyword(keyword)
    
    print("\n4. Collection completed - checking results...")
    
    if result and 'trend' in result.get('results', {}):
        trend_data = result['results']['trend']
        keywordGroups_count = len(trend_data.get('keywordGroups', []))
        
        print(f"Final keywordGroups count: {keywordGroups_count}")
        
        if keywordGroups_count == 0:
            print("*** PROBLEM: Still getting empty keywordGroups ***")
            print("This means the search_options tracing should show the issue")
        else:
            print("*** SUCCESS: keywordGroups has data ***")
    
except Exception as e:
    print(f"ERROR: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("API MANAGER CALL PATH TRACKING COMPLETED")
print("="*60)
