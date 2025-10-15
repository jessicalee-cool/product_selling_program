"""
검색 결과 스키마 정의 모듈

이 모듈은 네이버 검색 API 결과의 구조를 정의합니다.
- 기본 검색 결과 스키마
- 쇼핑 검색 결과 스키마
- 블로그 검색 결과 스키마
"""

from typing import Dict, List, Optional, Any, TypedDict
from datetime import datetime

class SearchResultItem(TypedDict, total=False):
    """검색 결과 항목 기본 스키마"""
    title: str  # 제목
    link: str  # 링크 URL
    description: Optional[str]  # 설명
    source_type: Optional[str]  # 소스 유형


class ShoppingResultItem(SearchResultItem, total=False):
    """쇼핑 검색 결과 항목 스키마"""
    productId: str  # 제품 ID
    productType: str  # 제품 유형
    brand: Optional[str]  # 브랜드
    maker: Optional[str]  # 제조사
    category1: Optional[str]  # 대분류
    category2: Optional[str]  # 중분류
    category3: Optional[str]  # 소분류
    category4: Optional[str]  # 세분류
    lprice: str  # 최저가
    hprice: Optional[str]  # 최고가
    mallName: Optional[str]  # 쇼핑몰 이름
    image: Optional[str]  # 이미지 URL
    reviewCount: Optional[int]  # 리뷰 수
    purchaseCount: Optional[int]  # 구매 수
    score: Optional[float]  # 신뢰도 점수


class BlogResultItem(SearchResultItem, total=False):
    """블로그 검색 결과 항목 스키마"""
    bloggerName: str  # 블로거 이름
    bloggerLink: str  # 블로거 링크
    postdate: str  # 작성일
    thumbnail: Optional[str]  # 썸네일 URL


class SearchResultSchema:
    """검색 결과 기본 스키마"""
    
    @staticmethod
    def validate(data: Dict[str, Any]) -> bool:
        """
        검색 결과 데이터 유효성 검증
        
        Args:
            data: 검증할 검색 결과 데이터
            
        Returns:
            bool: 유효성 여부
        """
        # 필수 키 확인
        if "items" not in data:
            return False
            
        # 타입 확인
        if not isinstance(data["items"], list):
            return False
            
        return True
    
    @staticmethod
    def format(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        검색 결과 데이터 표준 형식으로 변환
        
        Args:
            data: 변환할 검색 결과 데이터
            
        Returns:
            Dict: 표준화된 검색 결과 데이터
        """
        # 입력 데이터가 유효하지 않으면 기본값 반환
        if not SearchResultSchema.validate(data):
            return {
                "items": [],
                "timestamp": datetime.now().isoformat(),
                "metadata": {
                    "source": "naver",
                    "type": "search",
                    "count": 0
                }
            }
        
        # 메타데이터 표준화
        if "metadata" not in data:
            data["metadata"] = {
                "source": "naver",
                "type": "search",
                "count": len(data.get("items", [])),
                "collection_time": datetime.now().isoformat()
            }
        
        # 시간 정보 추가
        if "timestamp" not in data:
            data["timestamp"] = datetime.now().isoformat()
        
        # 항목 수 정보 추가
        if "total" not in data:
            data["total"] = len(data.get("items", []))
        
        return data


class ShoppingResultSchema(SearchResultSchema):
    """쇼핑 검색 결과 스키마"""
    
    @staticmethod
    def format(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        쇼핑 검색 결과 데이터 표준 형식으로 변환
        
        Args:
            data: 변환할 쇼핑 검색 결과 데이터
            
        Returns:
            Dict: 표준화된 쇼핑 검색 결과 데이터
        """
        # 기본 포맷 적용
        formatted_data = SearchResultSchema.format(data)
        
        # 쇼핑 특화 메타데이터 추가
        if "metadata" in formatted_data:
            formatted_data["metadata"]["type"] = "shopping_search"
        
        # 가격 정보 통계 추가
        if "price_stats" not in formatted_data and "items" in formatted_data:
            # 가격 추출 (문자열 -> 정수 변환)
            prices = []
            for item in formatted_data.get("items", []):
                try:
                    if "lprice" in item:
                        prices.append(int(item["lprice"]))
                except (ValueError, TypeError):
                    pass
            
            # 통계 계산
            if prices:
                formatted_data["price_stats"] = {
                    "min": min(prices),
                    "max": max(prices),
                    "avg": sum(prices) / len(prices),
                    "count": len(prices)
                }
        
        return formatted_data


class BlogResultSchema(SearchResultSchema):
    """블로그 검색 결과 스키마"""
    
    @staticmethod
    def format(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        블로그 검색 결과 데이터 표준 형식으로 변환
        
        Args:
            data: 변환할 블로그 검색 결과 데이터
            
        Returns:
            Dict: 표준화된 블로그 검색 결과 데이터
        """
        # 기본 포맷 적용
        formatted_data = SearchResultSchema.format(data)
        
        # 블로그 특화 메타데이터 추가
        if "metadata" in formatted_data:
            formatted_data["metadata"]["type"] = "blog_search"
        
        # 날짜 정보 통계 추가 (있는 경우)
        if "date_stats" not in formatted_data and "items" in formatted_data:
            # 날짜 추출
            dates = []
            for item in formatted_data.get("items", []):
                if "postdate" in item:
                    dates.append(item["postdate"])
            
            # 통계 계산
            if dates:
                formatted_data["date_stats"] = {
                    "earliest": min(dates),
                    "latest": max(dates),
                    "count": len(dates)
                }
        
        return formatted_data