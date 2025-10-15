"""
Scan for dummy/mock/fallback data patterns in API modules
"""
import os
import re
from pathlib import Path

def scan_for_dangerous_patterns():
    # API directories
    api_dir = Path(r"D:\구매대행분석\src\collectors\base_collectors\naver\modules\apis\core")
    manager_dir = Path(r"D:\구매대행분석\src\collectors\base_collectors\naver\modules\apis\managers")
    
    # Danger patterns to search
    danger_patterns = {
        'dummy': r'\bdummy\b',
        'mock': r'\bmock\b', 
        'fallback': r'\bfallback\b',
        'fake': r'\bfake\b',
        'test_data': r'\btest_data\b',
        'empty_dict': r'return\s+\{\s*\}',
        'empty_list': r'return\s+\[\s*\]',
        'except_return': r'except.*:\s*return',
        'except_pass': r'except.*:\s*pass',
    }
    
    print("=" * 70)
    print("SCANNING FOR DUMMY/MOCK/FALLBACK DATA PATTERNS")
    print("=" * 70)
    
    total_issues = 0
    file_results = {}
    
    # Check all Python files
    for directory in [api_dir, manager_dir]:
        if not directory.exists():
            print(f"Warning: {directory} does not exist")
            continue
            
        print(f"\nScanning: {directory.name}/")
        print("-" * 50)
        
        for py_file in directory.glob("*.py"):
            if py_file.name.startswith("__"):
                continue
                
            issues = []
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    lines = content.split('\n')
                    
                    # Check each pattern
                    for pattern_name, pattern in danger_patterns.items():
                        matches = []
                        for i, line in enumerate(lines, 1):
                            if re.search(pattern, line, re.IGNORECASE):
                                matches.append((i, line.strip()))
                        
                        if matches:
                            issues.append({
                                'pattern': pattern_name,
                                'matches': matches
                            })
                            total_issues += len(matches)
                    
                    if issues:
                        file_results[py_file.name] = issues
                        print(f"\n[WARNING] {py_file.name}:")
                        for issue in issues:
                            print(f"  Pattern '{issue['pattern']}':")
                            for line_num, line_text in issue['matches'][:3]:  # Show first 3
                                print(f"    Line {line_num}: {line_text[:80]}")
                            if len(issue['matches']) > 3:
                                print(f"    ... and {len(issue['matches'])-3} more")
                    else:
                        print(f"[OK] {py_file.name} - Clean")
                        
            except Exception as e:
                print(f"[ERROR] {py_file.name}: {e}")
    
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    
    if total_issues == 0:
        print("SUCCESS: No dummy/mock/fallback patterns found!")
    else:
        print(f"ALERT: Found {total_issues} potential issues in {len(file_results)} files")
        print("\nFiles with issues:")
        for filename in file_results:
            pattern_names = [issue['pattern'] for issue in file_results[filename]]
            print(f"  - {filename}: {', '.join(pattern_names)}")
        
        print("\nRecommendation: Review and fix these patterns immediately")
    
    return file_results

if __name__ == "__main__":
    results = scan_for_dangerous_patterns()
