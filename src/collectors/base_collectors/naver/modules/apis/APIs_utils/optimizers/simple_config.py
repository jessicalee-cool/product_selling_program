# 간단한 config_loader (임시 우회용)
import json
import os

def load_config(category, platform, config_name):
    """간단한 설정 로더"""
    # 기본 설정 경로
    config_path = rf"D:\구매대행분석\config\{category}\{platform}\{config_name}.json"
    
    try:
        if os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        print(f"설정 로드 실패: {e}")
    
    # 기본 설정 반환
    if config_name == "search_optimization":
        return {
            "ingredient_modules": {
                "enabled": True,
                "modules": {
                    "cosmetics": {
                        "search_types": ["화장품성분", "탈모관리성분", "검버섯관리성분"],
                        "file_path": "cosmetics.json"
                    },
                    "health_supplements": {
                        "search_types": ["건강기능식품성분"],
                        "file_path": "health_supplements.json" 
                    },
                    "herbs_foods": {
                        "search_types": ["건강식품성분"],
                        "file_path": "herbs_foods.json"
                    }
                }
            },
            "api_settings": {
                "blog": {
                    "default_display": 10,
                    "default_sort": "sim"
                }
            }
        }
    
    return {}
