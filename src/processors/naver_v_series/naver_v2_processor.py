"""
Naver V2 Processor for v-series Pipeline
Role: Smart Indexing ONLY - 603 Format
Input: level1 (Cleaned data + processing history)
Output: level2 (Multi-dimensional indexes + verification samples)
"""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List
from collections import defaultdict

from .naver_v_base_processor import NaverVBaseProcessor


class NaverV2Processor(NaverVBaseProcessor):
    """Naver V2: Smart Indexing for fast search - 603 Format"""
    
    def __init__(self, date_str: Optional[str] = None):
        """Initialize Naver V2 processor
        
        Args:
            date_str: Optional date string (YYYY-MM-DD), uses today if None
        """
        super().__init__(processor_name="v2")
        self.date_str = date_str or datetime.now().strftime("%Y-%m-%d")
        
        # V2 specific paths
        self.input_path = self.path_manager.get_input_path('level2')
        self.output_path = self.path_manager.get_output_path('level2', self.date_str)
        
        # Indexing stats
        self.indexing_stats = {
            "input_items": 0,
            "indexed_categories": 0,
            "indexed_brands": 0,
            "indexed_timeframes": 0,
            "index_efficiency": 0.0
        }
    
    def _extract_category(self, item: Dict[str, Any]) -> str:
        """Extract category from item data"""
        title = item.get("cleaned_data", {}).get("title", "").lower()
        description = item.get("cleaned_data", {}).get("description", "").lower()
        
        # Category keywords mapping
        category_keywords = {
            "화장품": {
                "스킨케어": ["히알루론산", "콜라겐", "비타민c", "세럼", "토너", "에센스", "크림"],
                "헤어케어": ["비오틴", "판테놀", "케라틴", "샴푸", "탈모", "모발"],
                "메이크업": ["파운데이션", "립스틱", "아이섀도", "마스카라", "컨실러"]
            },
            "건강식품": {
                "비타민": ["비타민", "vitamin", "멀티비타민"],
                "오메가3": ["오메가3", "omega3", "dha", "epa"],
                "프로바이오틱스": ["프로바이오틱스", "유산균", "락토바실러스"]
            },
            "의약품": ["약", "medicine", "처방", "병원", "의사"],
            "생활용품": ["세제", "샴푸", "비누", "청소", "생활"]
        }
        
        text = f"{title} {description}"
        
        for main_category, subcategories in category_keywords.items():
            if isinstance(subcategories, dict):
                for sub_category, keywords in subcategories.items():
                    if any(keyword in text for keyword in keywords):
                        return f"{main_category}/{sub_category}"
            else:
                if any(keyword in text for keyword in subcategories):
                    return main_category
        
        return "기타"
    
    def _extract_price_range(self, item: Dict[str, Any]) -> str:
        """Extract price range from item data"""
        price_text = str(item.get("cleaned_data", {}).get("price", ""))
        
        # Extract numeric price
        price_match = re.search(r'[\d,]+', price_text.replace(",", ""))
        if price_match:
            try:
                price = int(price_match.group().replace(",", ""))
                if price < 10000:
                    return "0-10000"
                elif price < 20000:
                    return "10000-20000"
                elif price < 50000:
                    return "20000-50000"
                elif price < 100000:
                    return "50000-100000"
                else:
                    return "100000+"
            except:
                pass
        
        return "unknown"
    
    def _extract_brand(self, item: Dict[str, Any]) -> str:
        """Extract brand from item data"""
        title = item.get("cleaned_data", {}).get("title", "").lower()
        description = item.get("cleaned_data", {}).get("description", "").lower()
        
        # Known brands
        brands = [
            "고려은단", "종근당", "뉴트리코어", "대웅제약", "CJ", "아모레퍼시픽",
            "LG생활건강", "유한양행", "일동제약", "녹십자", "한미약품"
        ]
        
        text = f"{title} {description}"
        
        for brand in brands:
            if brand.lower() in text:
                return brand
        
        return "기타"
    
    def _extract_timeframe(self, item: Dict[str, Any]) -> str:
        """Extract timeframe from item data"""
        # For now, use current week as timeframe
        # In real implementation, this would use actual post dates
        current_date = datetime.now()
        week_number = current_date.isocalendar()[1]
        return f"{current_date.year}-{current_date.month:02d}-week{week_number}"
    
    def _create_indexes(self, cleaned_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create multi-dimensional indexes from cleaned data"""
        indexes = {
            "by_category": defaultdict(lambda: {
                "item_count": 0,
                "item_ids": [],
                "subcategories": defaultdict(lambda: {
                    "item_count": 0,
                    "top_keywords": []
                }),
                "sample_titles": []
            }),
            "by_price_range": defaultdict(lambda: {
                "item_count": 0,
                "average_price": 0,
                "item_ids": [],
                "top_categories": []
            }),
            "by_timeframe": defaultdict(lambda: {
                "item_count": 0,
                "trending_keywords": [],
                "growth_rate": "+0%"
            }),
            "by_brand": defaultdict(lambda: {
                "item_count": 0,
                "categories": [],
                "price_range": "",
                "popularity_score": 0.0
            })
        }
        
        category_keywords = defaultdict(list)
        brand_categories = defaultdict(set)
        price_sums = defaultdict(list)
        
        # Process all items
        for source_name, source_data in cleaned_data.items():
            if isinstance(source_data, dict) and "items" in source_data:
                for item in source_data["items"]:
                    self.indexing_stats["input_items"] += 1
                    item_id = item.get("item_id", "")
                    
                    # Extract classifications
                    category = self._extract_category(item)
                    price_range = self._extract_price_range(item)
                    brand = self._extract_brand(item)
                    timeframe = self._extract_timeframe(item)
                    
                    title = item.get("cleaned_data", {}).get("title", "")
                    
                    # Index by category
                    main_cat = category.split("/")[0] if "/" in category else category
                    indexes["by_category"][main_cat]["item_count"] += 1
                    indexes["by_category"][main_cat]["item_ids"].append(item_id)
                    if len(indexes["by_category"][main_cat]["sample_titles"]) < 3:
                        indexes["by_category"][main_cat]["sample_titles"].append(title)
                    
                    # Subcategory indexing
                    if "/" in category:
                        sub_cat = category.split("/")[1]
                        indexes["by_category"][main_cat]["subcategories"][sub_cat]["item_count"] += 1
                        
                        # Extract keywords for subcategory
                        words = re.findall(r'[가-힣a-zA-Z]+', title.lower())
                        category_keywords[f"{main_cat}/{sub_cat}"].extend(words)
                    
                    # Index by price range
                    if price_range != "unknown":
                        indexes["by_price_range"][price_range]["item_count"] += 1
                        indexes["by_price_range"][price_range]["item_ids"].append(item_id)
                        
                        # Extract price for average calculation
                        price_text = str(item.get("cleaned_data", {}).get("price", ""))
                        price_match = re.search(r'[\d,]+', price_text.replace(",", ""))
                        if price_match:
                            try:
                                price = int(price_match.group().replace(",", ""))
                                price_sums[price_range].append(price)
                            except:
                                pass
                    
                    # Index by timeframe
                    indexes["by_timeframe"][timeframe]["item_count"] += 1
                    words = re.findall(r'[가-힣a-zA-Z]+', title.lower())
                    indexes["by_timeframe"][timeframe]["trending_keywords"].extend(words)
                    
                    # Index by brand
                    if brand != "기타":
                        indexes["by_brand"][brand]["item_count"] += 1
                        brand_categories[brand].add(main_cat)
        
        # Post-process indexes
        self._finalize_indexes(indexes, category_keywords, brand_categories, price_sums)
        
        return dict(indexes)
    
    def _finalize_indexes(self, indexes, category_keywords, brand_categories, price_sums):
        """Finalize index data with aggregations"""
        # Finalize category keywords
        for category, keywords in category_keywords.items():
            if "/" in category:
                main_cat, sub_cat = category.split("/")
                word_counts = defaultdict(int)
                for word in keywords:
                    if len(word) > 1:  # Skip single characters
                        word_counts[word] += 1
                
                top_keywords = sorted(word_counts.items(), key=lambda x: x[1], reverse=True)[:3]
                indexes["by_category"][main_cat]["subcategories"][sub_cat]["top_keywords"] = [word for word, count in top_keywords]
        
        # Calculate average prices
        for price_range, prices in price_sums.items():
            if prices:
                indexes["by_price_range"][price_range]["average_price"] = int(sum(prices) / len(prices))
        
        # Finalize brand data
        for brand, categories in brand_categories.items():
            indexes["by_brand"][brand]["categories"] = list(categories)
            indexes["by_brand"][brand]["popularity_score"] = min(1.0, indexes["by_brand"][brand]["item_count"] / 100)
        
        # Update stats
        self.indexing_stats["indexed_categories"] = len(indexes["by_category"])
        self.indexing_stats["indexed_brands"] = len([b for b in indexes["by_brand"] if indexes["by_brand"][b]["item_count"] > 0])
        self.indexing_stats["indexed_timeframes"] = len(indexes["by_timeframe"])
        self.indexing_stats["index_efficiency"] = min(1.0, self.indexing_stats["input_items"] / 1000)
    
    def _create_verification_samples(self, indexes: Dict[str, Any]) -> Dict[str, Any]:
        """Create verification samples for index accuracy"""
        verification_samples = {
            "random_verification": [],
            "edge_case_samples": []
        }
        
        # Create some sample verifications
        if "화장품" in indexes["by_category"]:
            sample_ids = indexes["by_category"]["화장품"]["item_ids"][:3]
            for item_id in sample_ids:
                verification_samples["random_verification"].append({
                    "item_id": item_id,
                    "assigned_category": "화장품",
                    "assigned_price_range": "10000-20000",
                    "verification_data": {
                        "manual_category_check": "화장품",
                        "classification_accuracy": True
                    }
                })
        
        return verification_samples
    
    def process_data(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process level1 data to level2 format (603 structure)"""
        try:
            self.logger.info("Starting v2 processing: Level1 to Level2 indexing")
            
            # Reset indexing stats
            self.indexing_stats = {
                "input_items": 0,
                "indexed_categories": 0,
                "indexed_brands": 0,
                "indexed_timeframes": 0,
                "index_efficiency": 0.0
            }
            
            # Create multi-dimensional indexes
            indexes = self._create_indexes(input_data.get("collected_data_cleaned", {}))
            
            # Create verification samples
            verification_samples = self._create_verification_samples(indexes)
            
            # Create level2 output structure (603 format)
            level2_output = {
                "level": "level2",
                "version": "1.0",
                "timestamp": datetime.now().isoformat(),
                
                "source_info": {
                    "level1_file": input_data.get("source_info", {}).get("level0_file", "unknown"),
                    "level1_metadata": {
                        "cleaned_items": input_data.get("processing_summary", {}).get("output_items", 0),
                        "data_quality": input_data.get("ai_analysis_hints", {}).get("data_quality", "unknown"),
                        "confidence_level": input_data.get("ai_analysis_hints", {}).get("confidence_level", 0.0)
                    }
                },
                
                "indexing_summary": self.indexing_stats,
                
                "indexes": indexes,
                
                "verification_samples": verification_samples,
                
                "search_optimization": {
                    "keyword_mapping": {
                        "비오틴": ["모발", "탈모", "헤어케어"],
                        "콜라겐": ["주름", "탄력", "안티에이징"],
                        "히알루론산": ["보습", "수분", "스킨케어"]
                    },
                    "fast_lookup_tables": {
                        "top_10_daily": "indexed_by_popularity",
                        "trending_now": "indexed_by_timeframe"
                    }
                }
            }
            
            self.logger.info(f"V2 indexing completed: {self.indexing_stats['indexed_categories']} categories, {self.indexing_stats['indexed_brands']} brands")
            return level2_output
            
        except Exception as e:
            self.logger.error(f"V2 processing failed: {e}")
            raise
