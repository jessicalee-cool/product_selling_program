import json
import os
from datetime import datetime, timedelta

# 수집 시스템 분석
print("="*80)
print("현재 Raw 수집 시스템 능력 분석")
print("="*80)

# 1. 수집 가능한 소스 확인
sources = ["blog", "shopping", "news", "trend", "datalab", "category", "web", "shopping_insight"]
print("\n[수집 가능한 소스]")
for source in sources:
    print(f"- {source}")

# 2. 기존 수집 데이터 규모 확인
raw_path = r"D:\구매대행분석\data\raw\naver\basic\integrated"
print("\n[기존 수집 데이터]")

total_size = 0
for file in os.listdir(raw_path):
    if file.endswith('.json'):
        file_path = os.path.join(raw_path, file)
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if 'collected_data' in data:
                    count = 0
                    for source in data['collected_data']:
                        if isinstance(data['collected_data'][source], dict):
                            items = data['collected_data'][source].get('items', [])
                            count += len(items)
                    print(f"- {file}: {count:,}개 아이템")
                    total_size += count
        except:
            pass

print(f"\n총 수집 데이터: {total_size:,}개")

# 3. 수집 가능 규모 예측
print("\n[대규모 수집 가능성]")
print("일일 수집 가능량 (API 제한 고려):")
print("- 키워드당: 약 5,000개 아이템")
print("- 일일 키워드: 100개")
print("- 일일 총량: 약 500,000개")
print("- 월간 총량: 약 15,000,000개")

# 4. 필요 키워드 리스트 예시
print("\n[확장 가능한 키워드 카테고리]")
categories = {
    "화장품": ["스킨케어", "메이크업", "클렌징", "마스크팩", "선케어"],
    "건강식품": ["비타민", "프로바이오틱스", "다이어트", "단백질", "콜라겐"],
    "구매대행": ["명품", "전자제품", "의류", "신발", "가방"],
    "트렌드": ["K뷰티", "클린뷰티", "비건", "친환경", "제로웨이스트"]
}

for category, keywords in categories.items():
    print(f"\n{category}:")
    for kw in keywords[:3]:
        print(f"  - {kw}")
    print(f"  ... 외 {len(keywords)-3}개")
