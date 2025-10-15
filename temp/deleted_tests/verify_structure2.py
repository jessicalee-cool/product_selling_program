import json

# 파일 경로
raw_file = r"D:\구매대행분석\data\raw\naver\basic\integrated\20250814_104554_naver_integrated_탈모관리성분.json"
v0_file = r"D:\구매대행분석\data\processed\naver\level0_raw_integrated\20250815_233952_level0_탈모관리성분.json"

print("="*80)
print("실제 데이터 구조 상세 확인")
print("="*80)

# Raw 데이터 읽기
with open(raw_file, 'r', encoding='utf-8') as f:
    raw_data = json.load(f)

# v0 데이터 읽기
with open(v0_file, 'r', encoding='utf-8') as f:
    v0_data = json.load(f)

# 실제 데이터가 어디에 있는지 찾기
print("\n1. Raw 데이터 위치 찾기:")
for key in raw_data.keys():
    if isinstance(raw_data[key], list):
        print(f"  - {key}: 리스트, 길이 {len(raw_data[key])}")
    elif isinstance(raw_data[key], dict):
        print(f"  - {key}: 딕셔너리")
        # 하위 키 확인
        for subkey in list(raw_data[key].keys())[:5]:
            if isinstance(raw_data[key][subkey], list):
                print(f"    -> {subkey}: 리스트, 길이 {len(raw_data[key][subkey])}")

print("\n2. v0 데이터 위치 찾기:")
for key in v0_data.keys():
    if isinstance(v0_data[key], list):
        print(f"  - {key}: 리스트, 길이 {len(v0_data[key])}")
    elif isinstance(v0_data[key], dict):
        print(f"  - {key}: 딕셔너리")
        # 하위 키 확인
        for subkey in list(v0_data[key].keys())[:5]:
            if isinstance(v0_data[key][subkey], list):
                print(f"    -> {subkey}: 리스트, 길이 {len(v0_data[key][subkey])}")

# collected_data 확인
if 'collected_data' in raw_data:
    print("\n3. Raw collected_data 구조:")
    for key in list(raw_data['collected_data'].keys())[:5]:
        if isinstance(raw_data['collected_data'][key], list):
            print(f"  - {key}: {len(raw_data['collected_data'][key])}개")
            if raw_data['collected_data'][key]:
                first_item = raw_data['collected_data'][key][0]
                print(f"    첫 항목 키: {list(first_item.keys())}")

if 'collected_data' in v0_data:
    print("\n4. v0 collected_data 구조:")
    for key in list(v0_data['collected_data'].keys())[:5]:
        if isinstance(v0_data['collected_data'][key], list):
            print(f"  - {key}: {len(v0_data['collected_data'][key])}개")
            if v0_data['collected_data'][key]:
                first_item = v0_data['collected_data'][key][0]
                print(f"    첫 항목 키: {list(first_item.keys())}")

# 전체 데이터 개수 계산
raw_total = 0
v0_total = 0

if 'collected_data' in raw_data:
    for key in raw_data['collected_data']:
        if isinstance(raw_data['collected_data'][key], list):
            raw_total += len(raw_data['collected_data'][key])

if 'collected_data' in v0_data:
    for key in v0_data['collected_data']:
        if isinstance(v0_data['collected_data'][key], list):
            v0_total += len(v0_data['collected_data'][key])

print(f"\n5. 전체 데이터 개수:")
print(f"  Raw total: {raw_total}")
print(f"  v0 total: {v0_total}")
print(f"  보존율: {v0_total/raw_total*100:.1f}%" if raw_total > 0 else "N/A")
