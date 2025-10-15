#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Raw Data Collection Test - Safe Version
No Unicode characters, CMD compatible
"""

import sys
import os
import json
from datetime import datetime

# Encoding setup
import locale
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Add project root path
project_root = r"D:\구매대행분석"
if project_root not in sys.path:
    sys.path.insert(0, project_root)

def test_raw_collection():
    """Complete Raw Data Collection Test"""
    print("Raw Data Collection Test Started")
    print("=" * 50)
    
    # Test keywords
    test_keywords = [
        "패션",
        "건강기능식품성분", 
        "검버섯관리성분",
        "미국건강기능식품구매대행",
        "복지"
    ]
    
    try:
        # Import collector
        from src.collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector
        
        collector = NaverBaseCollector()
        print("Collector initialized successfully")
        
        results = {}
        
        # Test each keyword
        for i, keyword in enumerate(test_keywords, 1):
            print(f"\n[{i}/5] Testing keyword: {keyword}")
            print("-" * 30)
            
            try:
                print("Starting data collection...")
                result = collector.collect_by_keyword(keyword)
                
                if result and result.get('success'):
                    print("SUCCESS: Data collected")
                    
                    # Analyze results
                    collected_data = result.get('collected_data', {})
                    total_items = 0
                    
                    print("Analysis:")
                    for source, data in collected_data.items():
                        if isinstance(data, dict) and 'items' in data:
                            count = len(data['items'])
                            total_items += count
                            print(f"  {source}: {count} items")
                            
                            # Check expansion fields
                            if count > 0:
                                first_item = data['items'][0]
                                expanded_from = first_item.get('expanded_from', '')
                                expansion_type = first_item.get('expansion_type', '')
                                
                                if expanded_from or expansion_type:
                                    print(f"    Expansion: from='{expanded_from}', type='{expansion_type}'")
                                else:
                                    print(f"    No expansion (normal)")
                    
                    print(f"Total: {total_items} items")
                    
                    # Expansion info
                    expansion_info = result.get('expansion_info', {})
                    if expansion_info:
                        exp_type = expansion_info.get('expansion_type', 'none')
                        print(f"Expansion type: {exp_type}")
                    
                    results[keyword] = {
                        'success': True,
                        'total_items': total_items,
                        'sources': list(collected_data.keys()),
                        'expansion_info': expansion_info
                    }
                    
                else:
                    print(f"FAILED: {result}")
                    results[keyword] = {'success': False, 'error': str(result)}
                    
            except Exception as e:
                print(f"ERROR: {e}")
                results[keyword] = {'success': False, 'error': str(e)}
        
        # Summary
        print(f"\nTest Results Summary")
        print("=" * 50)
        
        success_count = sum(1 for r in results.values() if r.get('success'))
        total_keywords = len(test_keywords)
        
        print(f"Success Rate: {success_count}/{total_keywords}")
        
        for keyword, result in results.items():
            if result.get('success'):
                items = result.get('total_items', 0)
                exp_info = result.get('expansion_info', {})
                exp_type = exp_info.get('expansion_type', 'none') if exp_info else 'none'
                print(f"SUCCESS {keyword}: {items} items, expansion={exp_type}")
            else:
                error = result.get('error', 'Unknown')
                print(f"FAILED {keyword}: {error}")
        
        # Save results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        result_file = f"D:\\구매대행분석\\tests\\raw_test_{timestamp}.json"
        
        os.makedirs(os.path.dirname(result_file), exist_ok=True)
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        print(f"\nResults saved: {result_file}")
        
        return results
        
    except Exception as e:
        print(f"OVERALL ERROR: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("Starting Raw Collection Test")
    print("607 Fixes Verification")
    print("")
    
    results = test_raw_collection()
    
    if results:
        print("\nTest COMPLETED!")
    else:
        print("\nTest FAILED!")
