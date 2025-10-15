#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Raw Data Collection Complete Test Script
Verification for 607 fixes: API Manager + Trend API + Integration Module
"""

import sys
import os
import json
from datetime import datetime

# Add project root path
project_root = r"D:\구매대행분석"
if project_root not in sys.path:
    sys.path.insert(0, project_root)

def test_raw_collection():
    """Complete Raw Data Collection Test"""
    print("Raw Data Collection Complete Test Started")
    print("=" * 60)
    
    # Test keywords list
    test_keywords = [
        "패션",                           # General keyword (no expansion)
        "건강기능식품성분",                  # Ingredient expansion
        "검버섯관리성분",                   # Ingredient expansion  
        "미국건강기능식품구매대행",          # Ingredient expansion
        "복지"                            # Keyword expansion
    ]
    
    try:
        # Import Naver Base Collector
        from src.collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector
        
        # Initialize collector
        collector = NaverBaseCollector()
        print(f"NaverBaseCollector initialization success")
        
        results = {}
        
        # Test each keyword
        for i, keyword in enumerate(test_keywords, 1):
            print(f"\n[{i}/5] Keyword Test: '{keyword}'")
            print("-" * 40)
            
            try:
                # Execute collect_by_keyword method
                print(f"Data collection started...")
                result = collector.collect_by_keyword(keyword)
                
                if result and result.get('success'):
                    print(f"Collection SUCCESS!")
                    
                    # Analyze results
                    collected_data = result.get('collected_data', {})
                    total_items = 0
                    
                    print(f"Collection Results Analysis:")
                    for source, data in collected_data.items():
                        if isinstance(data, dict) and 'items' in data:
                            count = len(data['items'])
                            total_items += count
                            print(f"  - {source}: {count} items")
                            
                            # Check expansion fields (first item)
                            if count > 0:
                                first_item = data['items'][0]
                                has_expansion = any(key in first_item for key in ['expanded_from', 'expansion_type'])
                                if has_expansion:
                                    expanded_from = first_item.get('expanded_from', '')
                                    expansion_type = first_item.get('expansion_type', '')
                                    print(f"    EXPANSION FIELDS FOUND: expanded_from='{expanded_from}', expansion_type='{expansion_type}'")
                                else:
                                    print(f"    No expansion fields (normal)")
                    
                    print(f"Total Collection: {total_items} items")
                    
                    # Check expansion info
                    expansion_info = result.get('expansion_info', {})
                    if expansion_info:
                        print(f"Expansion Info: {expansion_info}")
                    
                    results[keyword] = {
                        'success': True,
                        'total_items': total_items,
                        'sources': list(collected_data.keys()),
                        'expansion_info': expansion_info
                    }
                    
                else:
                    print(f"Collection FAILED: {result}")
                    results[keyword] = {'success': False, 'error': str(result)}
                    
            except Exception as e:
                print(f"ERROR during keyword '{keyword}' test: {e}")
                results[keyword] = {'success': False, 'error': str(e)}
        
        # Overall results summary
        print(f"\nOverall Test Results Summary")
        print("=" * 60)
        
        success_count = sum(1 for r in results.values() if r.get('success'))
        total_keywords = len(test_keywords)
        
        print(f"Success Rate: {success_count}/{total_keywords} ({success_count/total_keywords*100:.1f}%)")
        
        for keyword, result in results.items():
            if result.get('success'):
                print(f"SUCCESS {keyword}: {result.get('total_items', 0)} items collected")
                if result.get('expansion_info'):
                    exp_type = result['expansion_info'].get('expansion_type', 'none')
                    print(f"   Expansion Type: {exp_type}")
            else:
                print(f"FAILED {keyword}: {result.get('error', 'Unknown error')}")
        
        # Save results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        result_file = f"D:\\구매대행분석\\tests\\raw_collection_test_{timestamp}.json"
        
        os.makedirs(os.path.dirname(result_file), exist_ok=True)
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        print(f"\nTest Results Saved: {result_file}")
        
        return results
        
    except Exception as e:
        print(f"ERROR during overall test execution: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("Raw Data Collection Complete Test Start")
    print("607 Fixes Verification: API Manager + Trend API + Integration Module")
    print("")
    
    results = test_raw_collection()
    
    if results:
        print("\nTest COMPLETED!")
    else:
        print("\nTest FAILED!")
