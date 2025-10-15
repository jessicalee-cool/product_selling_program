#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
데이터 변환 스크립트: config/paths 데이터를 config/expansion 형식으로 변환
목적: ingredient_groups_complete.json을 전체 성분확산을 포함하는 완전판으로 확장

작성일: 2025-08-06
"""

import json
import os
from pathlib import Path
from datetime import datetime

class IngredientGroupsBuilder:
    def __init__(self):
        # 현재 스크립트 위치 기준으로 경로 설정
        current_dir = Path(__file__).parent
        self.config_paths = current_dir.parent / "paths" / "ingredients"
        self.expansion_path = current_dir
        self.backup_path = current_dir.parent.parent / "backups"
        
        # 백업 디렉토리 생성
        self.backup_path.mkdir(exist_ok=True)
        
    def load_existing_health_supplements(self):
        """기존 건강기능식품 그룹 로드"""
        existing_file = self.expansion_path / "ingredient_groups_complete.json"
        
        with open(existing_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return {
            "name": "건강기능식품성분",
            "total_items": 200,
            "total_groups": data.get("total_groups", 40),
            "source_data": str(self.config_paths / "health_supplements.json"),
            "grouping_method": data.get("grouping_method", "효능 및 성분 특성별 5개씩 그룹화"),
            "groups": data.get("groups", {}),
            "market_analysis": data.get("market_analysis", {})
        }
    
    def create_cosmetics_groups(self):
        """화장품성분 40그룹 생성"""
        cosmetics_file = self.config_paths / "cosmetics.json"
        
        with open(cosmetics_file, 'r', encoding='utf-8') as f:
            cosmetics_data = json.load(f)
        
        # 모든 성분을 수집
        all_ingredients = []
        for category_name, ingredients in cosmetics_data.items():
            if isinstance(ingredients, list):
                for ingredient in ingredients:
                    ingredient['original_category'] = category_name
                    all_ingredients.append(ingredient)
        
        # 트렌드 점수 순으로 정렬
        all_ingredients.sort(key=lambda x: x.get('trend', x.get('트렌드', 0)), reverse=True)
        
        # 40개 그룹으로 분배
        groups = {}
        items_per_group = 5
        
        for i in range(40):
            group_key = f"화장품성분_그룹{i+1}"
            start_idx = i * items_per_group
            end_idx = start_idx + items_per_group
            
            group_ingredients = all_ingredients[start_idx:end_idx] if start_idx < len(all_ingredients) else []
            
            if group_ingredients:
                # 대표 카테고리 결정
                categories = [ing['original_category'] for ing in group_ingredients]
                main_category = max(set(categories), key=categories.count)
                
                # 평균 트렌드 계산
                avg_trend = sum(ing.get('trend', ing.get('트렌드', 0)) for ing in group_ingredients) / len(group_ingredients)
                
                # 시장 점유율 추정
                market_share = (avg_trend / 10) * 0.025
                
                groups[group_key] = {
                    "name": f"화장품_{main_category}_{i+1}군",
                    "ingredients": [ing['name'] for ing in group_ingredients],
                    "category": main_category,
                    "main_effects": group_ingredients[0].get('효능', ''),
                    "market_share": round(market_share, 4),
                    "avg_trend": round(avg_trend, 1)
                }
            else:
                # 빈 그룹 처리
                groups[group_key] = {
                    "name": f"화장품_예비_{i+1}군",
                    "ingredients": [],
                    "category": "예비",
                    "main_effects": "",
                    "market_share": 0.0,
                    "avg_trend": 0.0
                }
        
        return {
            "name": "화장품성분",
            "total_items": len(all_ingredients),
            "total_groups": 40,
            "source_data": str(cosmetics_file),
            "grouping_method": "트렌드 점수 기반 5개씩 그룹화",
            "groups": groups
        }

    def create_health_foods_groups(self):
        """건강식품성분 50그룹 생성"""
        herbs_file = self.config_paths / "herbs_foods.json"
        
        with open(herbs_file, 'r', encoding='utf-8') as f:
            herbs_data = json.load(f)
        
        # 모든 성분을 수집
        all_ingredients = []
        for category_name, ingredients in herbs_data.items():
            if isinstance(ingredients, list):
                for ingredient in ingredients:
                    ingredient['original_category'] = category_name
                    all_ingredients.append(ingredient)
        
        # 50개 그룹으로 분배
        groups = {}
        items_per_group = 5
        
        for i in range(50):
            group_key = f"건강식품성분_그룹{i+1}"
            start_idx = i * items_per_group
            end_idx = start_idx + items_per_group
            
            group_ingredients = all_ingredients[start_idx:end_idx] if start_idx < len(all_ingredients) else []
            
            if group_ingredients:
                # 대표 카테고리 결정
                categories = [ing['original_category'] for ing in group_ingredients]
                main_category = max(set(categories), key=categories.count)
                
                groups[group_key] = {
                    "name": f"건강식품_{main_category}_{i+1}군",
                    "ingredients": [ing['name'] for ing in group_ingredients],
                    "category": main_category,
                    "main_effects": group_ingredients[0].get('효능', ''),
                    "market_share": 0.02
                }
            else:
                # 빈 그룹 처리
                groups[group_key] = {
                    "name": f"건강식품_예비_{i+1}군",
                    "ingredients": [],
                    "category": "예비",
                    "main_effects": "",
                    "market_share": 0.0
                }
        
        return {
            "name": "건강식품성분",
            "total_items": len(all_ingredients),
            "total_groups": 50,
            "source_data": str(herbs_file),
            "grouping_method": "카테고리 기반 5개씩 그룹화",
            "groups": groups
        }

    def create_special_groups(self, special_type, group_count):
        """특수 성분확산 그룹 생성"""
        cosmetics_file = self.config_paths / "cosmetics.json"
        
        with open(cosmetics_file, 'r', encoding='utf-8') as f:
            cosmetics_data = json.load(f)
        
        if special_type == "hair_loss":
            # 탈모관리 관련 카테고리 (설정파일 반영)
            target_categories = ["발모/두피케어성분"]
            name_prefix = "탈모관리성분"
        elif special_type == "age_spot":
            # 검버섯관리 관련 카테고리 (설정파일 반영)  
            target_categories = ["색소침착케어성분"]
            name_prefix = "검버섯관리성분"
        else:
            return {}
        
        # 관련 성분 수집
        ingredients = []
        for category in target_categories:
            if category in cosmetics_data:
                category_ingredients = cosmetics_data[category]
                if isinstance(category_ingredients, list):
                    for ing in category_ingredients:
                        ing['original_category'] = category
                        ingredients.append(ing)
        
        # 그룹 생성 (25개 성분을 5개 그룹으로)
        groups = {}
        items_per_group = 5
        
        for i in range(group_count):
            group_key = f"{name_prefix}_그룹{i+1}"
            start_idx = i * items_per_group
            end_idx = start_idx + items_per_group
            
            group_ingredients = ingredients[start_idx:end_idx] if start_idx < len(ingredients) else []
            
            if group_ingredients:
                groups[group_key] = {
                    "name": f"{name_prefix}_{i+1}군",
                    "ingredients": [ing['name'] for ing in group_ingredients],
                    "category": special_type,
                    "main_effects": group_ingredients[0].get('효능', ''),
                    "market_share": 0.2
                }
            else:
                # 빈 그룹 처리
                groups[group_key] = {
                    "name": f"{name_prefix}_예비_{i+1}군",
                    "ingredients": [],
                    "category": special_type,
                    "main_effects": "",
                    "market_share": 0.0
                }
        
        return {
            "name": name_prefix,
            "total_items": len(ingredients),
            "total_groups": group_count,
            "source_data": str(cosmetics_file),
            "target_categories": target_categories,
            "grouping_method": f"{name_prefix} 전용 5개씩 그룹화",
            "groups": groups
        }

    def build_complete_groups(self):
        """완전한 ingredient_groups 파일 생성"""
        print("=== 성분확산 통합 파일 생성 시작 ===")
        
        # 1. 기존 파일 백업
        backup_file = self.backup_existing_file()
        
        # 2. 각 카테고리별 그룹 생성
        print("1. 기존 건강기능식품 로드...")
        health_supplements = self.load_existing_health_supplements()
        
        print("2. 화장품성분 40그룹 생성...")
        cosmetics = self.create_cosmetics_groups()
        
        print("3. 건강식품성분 50그룹 생성...")
        health_foods = self.create_health_foods_groups()
        
        print("4. 탈모관리성분 5그룹 생성...")
        hair_loss = self.create_special_groups("hair_loss", 5)
        
        print("5. 검버섯관리성분 5그룹 생성...")
        age_spot = self.create_special_groups("age_spot", 5)
        
        # 3. 통합 데이터 구조 생성
        complete_data = {
            "version": "2025.08.06_complete_all",
            "last_updated": datetime.now().strftime("%Y-%m-%d"),
            "description": "전체 성분확산 통합 정의 - 완전판",
            "total_categories": 5,
            "categories": {
                "health_supplements": health_supplements,
                "cosmetics": cosmetics,
                "health_foods": health_foods,
                "hair_loss": hair_loss,
                "age_spot": age_spot
            },
            "summary": {
                "total_groups": sum([
                    health_supplements.get("total_groups", 0),
                    cosmetics.get("total_groups", 0),
                    health_foods.get("total_groups", 0),
                    hair_loss.get("total_groups", 0),
                    age_spot.get("total_groups", 0)
                ]),
                "total_items": sum([
                    health_supplements.get("total_items", 0),
                    cosmetics.get("total_items", 0),
                    health_foods.get("total_items", 0),
                    hair_loss.get("total_items", 0),
                    age_spot.get("total_items", 0)
                ])
            }
        }
        
        # 4. 파일 저장
        output_file = self.expansion_path / "ingredient_groups_complete.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(complete_data, f, ensure_ascii=False, indent=2)
        
        print(f"6. 통합 파일 생성 완료: {output_file}")
        print(f"   - 총 카테고리: {complete_data['total_categories']}개")
        print(f"   - 총 그룹: {complete_data['summary']['total_groups']}개")
        print(f"   - 총 성분: {complete_data['summary']['total_items']}개")
        
        if backup_file:
            print(f"   - 백업 파일: {backup_file}")
        
        return output_file

    def backup_existing_file(self):
        """기존 파일 백업"""
        existing_file = self.expansion_path / "ingredient_groups_complete.json"
        if existing_file.exists():
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = self.backup_path / f"ingredient_groups_complete_{timestamp}.json"
            
            with open(existing_file, 'r', encoding='utf-8') as src:
                with open(backup_file, 'w', encoding='utf-8') as dst:
                    dst.write(src.read())
            
            print(f"기존 파일 백업 완료: {backup_file}")
            return backup_file
        return None

if __name__ == "__main__":
    builder = IngredientGroupsBuilder()
    try:
        result_file = builder.build_complete_groups()
        print(f"\n✅ 성공적으로 완료되었습니다: {result_file}")
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
