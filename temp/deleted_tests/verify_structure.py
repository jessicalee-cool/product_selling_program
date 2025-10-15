import json
import os

# Raw 파일과 v0 파일 경로
raw_file = r"D:\구매대행분석\data\raw\naver\basic\integrated\20250814_104554_naver_integrated_탈모관리성분.json"
v0_file = r"D:\구매대행분석\data\processed\naver\level0_raw_integrated\20250815_233952_level0_탈모관리성분.json"

print("="*80)
print("Raw vs v0 구조 비교 분석")
print("="*80)

# Raw 데이터 읽기
with open(raw_file, 'r', encoding='utf-8') as f:
    raw_data = json.load(f)

# v0 데이터 읽기
with open(v0_file, 'r', encoding='utf-8') as f:
    v0_data = json.load(f)

# 1. 최상위 키 비교
print("\n1. 최상위 구조 비교:")
print(f"Raw 최상위 키: {list(raw_data.keys())[:10]}")
print(f"v0 최상위 키: {list(v0_data.keys())[:10]}")

# 2. 메타데이터 비교
print("\n2. 메타데이터 구조:")
if 'expansion_info' in raw_data:
    print("Raw expansion_info 키:", list(raw_data['expansion_info'].keys()))
if 'expansion_info' in v0_data:
    print("v0 expansion_info 키:", list(v0_data['expansion_info'].keys()))

# 3. 데이터 항목 구조 비교
print("\n3. 데이터 항목 구조:")
# Raw 데이터 첫 항목 찾기
if 'items' in raw_data:
    first_raw_item = raw_data['items'][0] if raw_data['items'] else None
    if first_raw_item:
        print(f"Raw 첫 데이터 키: {list(first_raw_item.keys())}")

# v0 데이터 첫 항목 찾기
if 'items' in v0_data:
    first_v0_item = v0_data['items'][0] if v0_data['items'] else None
    if first_v0_item:
        print(f"v0 첫 데이터 키: {list(first_v0_item.keys())}")

# 4. 데이터 개수 비교
raw_count = len(raw_data.get('items', []))
v0_count = len(v0_data.get('items', []))
print(f"\n4. 데이터 개수:")
print(f"Raw items 개수: {raw_count}")
print(f"v0 items 개수: {v0_count}")

# 5. v0에 추가된 정보
print("\n5. v0에만 있는 추가 정보:")
v0_only_keys = set(v0_data.keys()) - set(raw_data.keys())
print(f"v0 추가 키: {v0_only_keys}")

# 6. AI 분석 적합성 평가
print("\n6. AI 분석 적합성 평가:")
print(f"- 구조 일관성: {raw_data.get('expansion_info') == v0_data.get('expansion_info')}")
print(f"- 데이터 보존율: {v0_count/raw_count*100:.1f}%" if raw_count > 0 else "N/A")
print(f"- 메타데이터 보존: {'expansion_info' in v0_data}")
print(f"- 버전 정보: {v0_data.get('version', 'None')}")
print(f"- 타임스탬프: {v0_data.get('timestamp', 'None')}")
