import json

# 파일 경로
raw_file = r"D:\구매대행분석\data\raw\naver\basic\integrated\20250814_104554_naver_integrated_탈모관리성분.json"
v0_file = r"D:\구매대행분석\data\processed\naver\level0_raw_integrated\20250815_233952_level0_탈모관리성분.json"

print("="*80)
print("collected_data 상세 구조 확인")
print("="*80)

# Raw 데이터 읽기
with open(raw_file, 'r', encoding='utf-8') as f:
    raw_data = json.load(f)

# v0 데이터 읽기
with open(v0_file, 'r', encoding='utf-8') as f:
    v0_data = json.load(f)

# collected_data의 모든 키 확인
print("\n1. Raw collected_data의 모든 키:")
if 'collected_data' in raw_data:
    cd_keys = list(raw_data['collected_data'].keys())
    print(f"  총 {len(cd_keys)}개의 키")
    for key in cd_keys[:10]:  # 처음 10개만
        data = raw_data['collected_data'][key]
        if isinstance(data, list):
            print(f"  - {key}: 리스트 ({len(data)}개)")
            if data and len(data) > 0:
                print(f"    첫 항목: {list(data[0].keys())}")
        elif isinstance(data, dict):
            print(f"  - {key}: 딕셔너리")
            for subkey in list(data.keys())[:3]:
                if isinstance(data[subkey], list):
                    print(f"    -> {subkey}: 리스트 ({len(data[subkey])}개)")

print("\n2. v0 collected_data의 모든 키:")
if 'collected_data' in v0_data:
    cd_keys = list(v0_data['collected_data'].keys())
    print(f"  총 {len(cd_keys)}개의 키")
    for key in cd_keys[:10]:  # 처음 10개만
        data = v0_data['collected_data'][key]
        if isinstance(data, list):
            print(f"  - {key}: 리스트 ({len(data)}개)")
            if data and len(data) > 0:
                print(f"    첫 항목: {list(data[0].keys())}")
        elif isinstance(data, dict):
            print(f"  - {key}: 딕셔너리")
            for subkey in list(data.keys())[:3]:
                if isinstance(data[subkey], list):
                    print(f"    -> {subkey}: 리스트 ({len(data[subkey])}개)")

# 실제 데이터 개수 계산
print("\n3. 실제 데이터 개수 계산:")
raw_total = 0
v0_total = 0

if 'collected_data' in raw_data:
    for key, value in raw_data['collected_data'].items():
        if isinstance(value, dict):
            for subkey, subvalue in value.items():
                if isinstance(subvalue, list):
                    raw_total += len(subvalue)
                    print(f"  Raw - {key}.{subkey}: {len(subvalue)}개")
        elif isinstance(value, list):
            raw_total += len(value)
            print(f"  Raw - {key}: {len(value)}개")

print(f"\n  Raw 총합: {raw_total}개")

if 'collected_data' in v0_data:
    for key, value in v0_data['collected_data'].items():
        if isinstance(value, dict):
            for subkey, subvalue in value.items():
                if isinstance(subvalue, list):
                    v0_total += len(subvalue)
        elif isinstance(value, list):
            v0_total += len(value)

print(f"  v0 총합: {v0_total}개")
print(f"  보존율: {v0_total/raw_total*100:.1f}%" if raw_total > 0 else "N/A")
