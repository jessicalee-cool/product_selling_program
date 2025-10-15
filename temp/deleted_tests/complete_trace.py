import sys
import os

# Add both src and root directory to Python path
project_root = r'D:\구매대행분석'
src_path = os.path.join(project_root, 'src')
sys.path.insert(0, project_root)
sys.path.insert(0, src_path)

print("="*60)
print("Complete search_options tracking")
print("="*60)

try:
    # Change working directory
    os.chdir(src_path)
    print(f"Working directory: {os.getcwd()}")
    
    # Base Collector import test
    print("\n1. Base Collector import test...")
    from collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector
    print("SUCCESS: NaverBaseCollector imported")
    
    # Initialize collector
    print("\n2. Initializing collector...")
    collector = NaverBaseCollector()
    print("SUCCESS: Collector initialized")
    
    # Test keyword
    keyword = "화장품성분"
    print(f"\n3. Testing keyword: {keyword}")
    
    # Get categories and mappings like in actual flow
    print("\n4. Getting categories and mappings...")
    categories = collector.category_manager.search_categories(keyword)
    mappings = collector.mapping_manager.get_keyword_mapping(keyword)
    
    print(f"   Categories found: {len(categories)}")
    print(f"   Mappings found: {len(mappings) if mappings else 0}")
    
    # Test _optimize_search_options with proper arguments
    print("\n5. Testing _optimize_search_options...")
    options = {}  # Empty options like in normal flow
    search_options = collector._optimize_search_options(keyword, categories, mappings, options)
    
    print("Generated search_options:")
    for key, value in search_options.items():
        print(f"   {key}: {value}")
    
    # Check enable_ingredient_expansion
    if 'enable_ingredient_expansion' in search_options:
        expansion_value = search_options['enable_ingredient_expansion']
        print(f"\nSUCCESS: enable_ingredient_expansion found: {expansion_value}")
        
        if expansion_value:
            print("CONFIRMED: Ingredient expansion is ENABLED")
        else:
            print("PROBLEM: Ingredient expansion is DISABLED")
    else:
        print("\nERROR: enable_ingredient_expansion MISSING!")
        print("This is the ROOT CAUSE of the problem!")
    
    # Also check expanded_keywords for comparison
    if 'expanded_keywords' in search_options:
        print(f"INFO: expanded_keywords found: {search_options['expanded_keywords']}")
    else:
        print("INFO: expanded_keywords not found")
        
except Exception as e:
    print(f"ERROR occurred: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("Complete tracking completed")
print("="*60)
