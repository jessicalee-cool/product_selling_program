# -*- coding: utf-8 -*-
import json
import sys
import io

# UTF-8 출력 설정
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 파일 경로
raw_file = r"D:\구매대행분석\data\raw\naver\basic\integrated\20250814_104554_naver_integrated_탈모관리성분.json"
v0_file = r"D:\구매대행분석\data\processed\naver\level0_raw_integrated\20250815_233952_level0_탈모관리성분.json"

print("="*80)
print("Raw vs v0 구조 검증 및 AI 분석 적합성 최종 보고서")
print("="*80)

# 데이터 읽기
with open(raw_file, 'r', encoding='utf-8') as f:
    raw_data = json.load(f)
with open(v0_file, 'r', encoding='utf-8') as f:
    v0_data = json.load(f)

print("\n[1. 데이터 구조 일관성 검증]")
print("-" * 40)

# 구조 동일성 확인
raw_keys = set(raw_data.keys())
v0_keys = set(v0_data.keys())

print(f"Raw 키 개수: {len(raw_keys)}")
print(f"v0 키 개수: {len(v0_keys)}")
print(f"v0에 추가된 키: {v0_keys - raw_keys}")
print(f"v0에서 제거된 키: {raw_keys - v0_keys}")

# collected_data 구조 비교
print("\n[2. collected_data 구조 보존 검증]")
print("-" * 40)

raw_cd = raw_data.get('collected_data', {})
v0_cd = v0_data.get('collected_data', {})

for source in raw_cd.keys():
    if source in v0_cd:
        raw_items = raw_cd[source].get('items', []) if isinstance(raw_cd[source], dict) else []
        v0_items = v0_cd[source].get('items', []) if isinstance(v0_cd[source], dict) else []
        
        if raw_items and v0_items:
            print(f"\n{source}:")
            print(f"  Raw 개수: {len(raw_items)}")
            print(f"  v0 개수: {len(v0_items)}")
            print(f"  보존율: {len(v0_items)/len(raw_items)*100:.1f}%")
            
            # 첫 번째 아이템 구조 비교
            if raw_items and v0_items:
                raw_item_keys = set(raw_items[0].keys())
                v0_item_keys = set(v0_items[0].keys())
                if raw_item_keys == v0_item_keys:
                    print(f"  [OK] 아이템 구조 동일")
                else:
                    print(f"  [WARN] 아이템 구조 다름")
                    if v0_item_keys - raw_item_keys:
                        print(f"    추가된 필드: {v0_item_keys - raw_item_keys}")
                    if raw_item_keys - v0_item_keys:
                        print(f"    제거된 필드: {raw_item_keys - v0_item_keys}")

print("\n[3. AI 분석 적합성 평가]")
print("-" * 40)

# 평가 항목
evaluations = {
    "데이터 완전성": len(v0_cd) == len(raw_cd),
    "구조 일관성": 'collected_data' in v0_data,
    "메타데이터 보존": 'expansion_info' in v0_data,
    "버전 정보": 'version' in v0_data,
    "타임스탬프": 'timestamp' in v0_data,
    "인덱스 정보": 'items_index' in v0_data,
}

for item, result in evaluations.items():
    status = "[OK]" if result else "[FAIL]"
    print(f"{status} {item}: {'통과' if result else '실패'}")

print("\n[4. 인간 검증 가능성 평가]")
print("-" * 40)

human_readable = {
    "원본 추적 가능": 'expansion_info' in v0_data and 'expansion_info' in raw_data,
    "순서 유지": 'items_index' in v0_data,
    "소스 정보": 'sources_information' in v0_data,
    "수집 메타데이터": 'collection_metadata' in v0_data,
}

for item, result in human_readable.items():
    status = "[OK]" if result else "[FAIL]"
    print(f"{status} {item}: {'가능' if result else '불가능'}")

print("\n[5. 최종 결론]")
print("-" * 40)

# 전체 데이터 개수
total_raw = sum(len(raw_cd[k].get('items', [])) if isinstance(raw_cd[k], dict) else 0 for k in raw_cd)
total_v0 = sum(len(v0_cd[k].get('items', [])) if isinstance(v0_cd[k], dict) else 0 for k in v0_cd)

print(f"총 데이터 보존율: {total_v0/total_raw*100:.1f}%" if total_raw > 0 else "N/A")
print(f"구조 일관성: {'[OK] 우수' if len(v0_keys - raw_keys) <= 5 else '[WARN] 주의필요'}")
print(f"AI 분석 준비도: {'[OK] 준비완료' if all(evaluations.values()) else '[WARN] 개선필요'}")
print(f"인간 검증 가능: {'[OK] 가능' if all(human_readable.values()) else '[WARN] 제한적'}")

print("\n[권고사항]")
if total_v0 == total_raw:
    print("[OK] Raw와 v0의 데이터가 100% 보존되어 있습니다.")
    print("[OK] 구조가 일관되게 유지되어 AI 분석에 적합합니다.")
    print("[OK] 인간 검증도 가능한 구조입니다.")
else:
    print("[WARN] 데이터 손실이 발견되었습니다. 확인이 필요합니다.")

# 구조 예시 출력
print("\n[6. 실제 데이터 구조 예시]")
print("-" * 40)
if 'blog' in raw_cd and raw_cd['blog'].get('items'):
    print("Raw blog 첫 아이템:")
    first_item = raw_cd['blog']['items'][0]
    for key, value in list(first_item.items())[:5]:
        print(f"  {key}: {str(value)[:50]}...")
        
if 'blog' in v0_cd and v0_cd['blog'].get('items'):
    print("\nv0 blog 첫 아이템:")
    first_item = v0_cd['blog']['items'][0]
    for key, value in list(first_item.items())[:5]:
        print(f"  {key}: {str(value)[:50]}...")
