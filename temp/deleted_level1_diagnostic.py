#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Level 1 품질 평가 시스템 진단 스크립트
"""

import sys
import json
from pathlib import Path

# Add project root to path
project_root = Path("D:/구매대행분석")
sys.path.append(str(project_root))

def analyze_level1_quality():
    """Level 1 품질 평가 결과 분석"""
    
    # Level 1 결과 파일 찾기
    level1_dir = project_root / "data" / "processed" / "naver" / "level1_quality_enhanced"
    
    if not level1_dir.exists():
        print("Level 1 데이터가 없습니다.")
        return
    
    # 최신 파일들 분석
    level1_files = list(level1_dir.glob("*.json"))
    if not level1_files:
        print("Level 1 결과 파일이 없습니다.")
        return
    
    print("=== Level 1 품질 평가 진단 ===")
    
    for file_path in level1_files[:2]:  # 처음 2개만 분석
        print(f"\n파일: {file_path.name}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 메타데이터 확인
            if "_level1_metadata" in data:
                metadata = data["_level1_metadata"]
                print(f"전체 품질 점수: {metadata.get('overall_score', 'N/A')}")
                print(f"전체 등급: {metadata.get('overall_grade', 'N/A')}")
                
                # 등급 분포
                grade_dist = metadata.get("grade_distribution", {})
                print(f"등급 분포:")
                for grade, count in grade_dist.items():
                    print(f"  {grade}: {count}개")
            
            # 개별 아이템 샘플 분석
            collected_data = data.get("collected_data", {})
            
            for source_name, source_data in collected_data.items():
                if isinstance(source_data, dict) and "items" in source_data:
                    items = source_data["items"]
                    if items and isinstance(items, list):
                        print(f"\n{source_name} 소스 샘플 분석:")
                        
                        # 첫 3개 아이템만 분석
                        for i, item in enumerate(items[:3]):
                            if "_quality" in item:
                                quality = item["_quality"]
                                print(f"  아이템 {i+1}:")
                                print(f"    제목: {item.get('title', 'N/A')[:50]}...")
                                print(f"    총점: {quality.get('total_score', 'N/A')}")
                                print(f"    등급: {quality.get('grade', 'N/A')}")
                                print(f"    키워드 관련성: {quality.get('keyword_relevance', 'N/A')}")
                                print(f"    시간 관련성: {quality.get('temporal_relevance', 'N/A')}")
                                print(f"    콘텐츠 품질: {quality.get('content_quality', 'N/A')}")
                        break
            
        except Exception as e:
            print(f"파일 분석 오류: {e}")

def analyze_keyword_relevance_issues():
    """키워드 관련성 평가의 문제점 분석"""
    
    print("\n=== 키워드 관련성 문제점 분석 ===")
    
    # 실제 RAW 데이터와 Level 1 결과 비교
    raw_dir = project_root / "data" / "raw" / "naver" / "basic" / "integrated"
    level1_dir = project_root / "data" / "processed" / "naver" / "level1_quality_enhanced"
    
    # 같은 파일명으로 비교
    for raw_file in raw_dir.glob("*.json"):
        level1_file = level1_dir / raw_file.name
        
        if level1_file.exists():
            print(f"\n{raw_file.name} 키워드 관련성 분석:")
            
            try:
                # RAW 데이터 로드
                with open(raw_file, 'r', encoding='utf-8') as f:
                    raw_data = json.load(f)
                
                # Level 1 데이터 로드  
                with open(level1_file, 'r', encoding='utf-8') as f:
                    level1_data = json.load(f)
                
                # 키워드 추출
                keyword = raw_data.get("expansion_info", {}).get("keyword", "알 수 없음")
                print(f"키워드: {keyword}")
                
                # Shopping 데이터 분석 (관련성이 높아야 함)
                shopping_data = level1_data.get("collected_data", {}).get("shopping", {})
                if "items" in shopping_data:
                    shopping_items = shopping_data["items"]
                    if shopping_items:
                        print(f"Shopping 아이템 수: {len(shopping_items)}")
                        
                        # 키워드 관련성 점수 분포 확인
                        relevance_scores = []
                        for item in shopping_items[:10]:  # 처음 10개만
                            if "_quality" in item:
                                score = item["_quality"].get("keyword_relevance", 0)
                                relevance_scores.append(score)
                                
                                # 낮은 점수인 경우 상세 분석
                                if score < 50:
                                    title = item.get("title", "")
                                    print(f"  낮은 점수 사례 (점수: {score}):")
                                    print(f"    제목: {title}")
                                    print(f"    키워드 포함 여부: {keyword in title.lower()}")
                        
                        if relevance_scores:
                            avg_score = sum(relevance_scores) / len(relevance_scores)
                            print(f"평균 키워드 관련성: {avg_score:.1f}")
                            print(f"최고점: {max(relevance_scores)}")
                            print(f"최저점: {min(relevance_scores)}")
                
            except Exception as e:
                print(f"분석 오류: {e}")
            
            break  # 첫 번째 파일만 분석

if __name__ == "__main__":
    analyze_level1_quality()
    analyze_keyword_relevance_issues()
