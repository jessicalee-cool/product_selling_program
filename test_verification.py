"""
통합 데이터에서 개별 API 검증 방법 테스트
"""

import json
import sys
sys.path.insert(0, 'D:/구매대행분석')

# 통합 데이터 구조 예시
integrated_data = {
    "schema_version": "3.0",
    "success": True,
    "sources_information": {
        "blog": {"status": "success", "count": 10, "has_data": True},
        "shopping": {"status": "success", "count": 20, "has_data": True},
        "news": {"status": "error", "count": 0, "has_data": False, "error": "API 호출 실패"},
        "trend": {"status": "success", "count": 5, "has_data": True},
        "datalab": {"status": "success", "count": 30, "has_data": True},
        "web": {"status": "success", "count": 15, "has_data": True},
        "category": {"status": "success", "count": 3, "has_data": True},
        "shopping_insight": {"status": "error", "count": 0, "has_data": False}
    },
    "collected_data": {
        "blog": {"items": [{"title": "테스트"}] * 10},
        "shopping": {"items": [{"title": "상품"}] * 20},
        "news": {"items": [], "error": "API 호출 실패"},
        # ...
    }
}

print("=" * 50)
print("현재도 통합 데이터에서 개별 API 검증 가능!")
print("=" * 50)

# 1. 각 API 상태 확인
print("\n[개별 API 상태]")
for api, info in integrated_data["sources_information"].items():
    status = "OK" if info["status"] == "success" else "FAIL"
    print(f"{api}: {status} - {info['count']}개 수집")
    if info.get("error"):
        print(f"  → 오류: {info['error']}")

# 2. 실패한 API 감지
failed_apis = [
    api for api, info in integrated_data["sources_information"].items()
    if info["status"] != "success"
]
print(f"\n[실패한 API]: {failed_apis}")

# 3. 데이터 품질 확인
print("\n[데이터 품질 검증]")
for api, data in integrated_data["collected_data"].items():
    items = data.get("items", [])
    if items:
        print(f"{api}: {len(items)}개 아이템 확인")
    else:
        print(f"{api}: 데이터 없음 WARNING")

print("\n결론: 현재도 통합 데이터에서 개별 API 검증 가능!")
print("단, 더 상세한 검증을 위해 로그 시스템 강화 권장")
