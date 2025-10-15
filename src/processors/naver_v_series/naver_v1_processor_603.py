"""
Naver V1 Processor - 603 Complete Format Implementation
Role: Data Cleaning + Complete Processing History (Level1 = 정제 + 처리 이력)
Input: Level0 (Raw + AI metadata)
Output: Level1 with complete cleaning logs and item tracking
"""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple

from utils.common.logging_utils import get_logger


class NaverV1Processor:
    """603 Format - Level1: Data Cleaning + Complete Processing History"""
    
    def __init__(self):
        self.logger = get_logger('NaverV.v1')
        self.processing_stats = {}
        
    def process_file(self, level0_file_path: str, keyword: str) -> str:
        """Process Level0 file to Level1 format with complete 603 structure"""
        
        try:
            self.logger.info(f"Processing Level0 file: {level0_file_path}")
            
            # Load Level0 data
            with open(level0_file_path, 'r', encoding='utf-8') as f:
                level0_data = json.load(f)
            
            self.logger.info("Starting v1 processing: Level0 to Level1 conversion")
            
            # Generate Level1 structure according to 603 format
            level1_data = self._create_603_level1_structure(level0_data, keyword)
            
            # Save output
            output_path = self._get_output_path(keyword)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(level1_data, f, ensure_ascii=False, indent=2)
            
            output_items = level1_data.get("processing_summary", {}).get("output_items", 0)
            retention_rate = level1_data.get("processing_summary", {}).get("retention_rate", 0)
            self.logger.info(f"V1 processing completed: {output_items} items processed ({retention_rate:.2f}% retention)")
            self.logger.info(f"Output saved: {output_path}")
            
            return output_path
            
        except Exception as e:
            self.logger.error(f"V1 processing failed: {str(e)}")
            raise
    
    def _create_603_level1_structure(self, level0_data: Dict[str, Any], keyword: str) -> Dict[str, Any]:
        """Create complete 603 Level1 structure"""
        
        # Initialize processing statistics
        self._initialize_processing_stats()
        
        # Extract Level0 metadata
        level0_metadata = level0_data.get("_level0_metadata", {})
        input_items = level0_metadata.get("total_items", 0)
        
        # Process collected data with complete tracking
        cleaned_data, processing_summary = self._process_collected_data_with_tracking(
            level0_data.get("collected_data", {}), keyword
        )
        
        # Calculate processing summary
        output_items = processing_summary["output_items"]
        retention_rate = (output_items / input_items * 100) if input_items > 0 else 0
        
        # Create 603 Level1 structure
        level1_structure = {
            # 603 Level1 Header
            "level": "level1",
            "version": "1.0",
            "timestamp": datetime.now().isoformat(),
            
            # 603 Source Information
            "source_info": {
                "v0_file": Path(level0_data.get("source_info", {}).get("input_type", "unknown")).name,
                "v0_metadata": {
                    "total_items": input_items,
                    "completeness_score": level0_metadata.get("completeness_score", 0),
                    "processing_hints": level0_metadata.get("processing_hints", [])
                },
                "processor": "NaverV1Processor",
                "processing_time": datetime.now().isoformat()
            },
            
            # 603 Processing Summary
            "processing_summary": {
                "input_items": input_items,
                "output_items": output_items,
                "removed_items": input_items - output_items,
                "retention_rate": round(retention_rate, 2),
                "cleaning_actions": self.processing_stats["cleaning_actions"],
                "processing_time_ms": processing_summary.get("processing_time_ms", 0),
                "quality_indicators": self._assess_cleaning_quality(retention_rate)
            },
            
            # 603 Cleaned Data
            "collected_data_cleaned": cleaned_data,
            
            # 603 AI Analysis Hints for Level1
            "ai_analysis_hints": self._generate_level1_ai_hints(
                retention_rate, self.processing_stats, level0_metadata
            ),
            
            # 603 Processing Recommendations
            "next_level_recommendations": self._generate_next_level_recommendations(
                output_items, retention_rate, self.processing_stats
            )
        }
        
        return level1_structure
    
    def _initialize_processing_stats(self):
        """Initialize processing statistics tracking"""
        self.processing_stats = {
            "cleaning_actions": {
                "duplicates_removed": 0,
                "empty_items_removed": 0,
                "encoding_fixed": 0,
                "html_tags_cleaned": 0,
                "special_chars_cleaned": 0,
                "whitespace_normalized": 0
            },
            "item_tracking": {},
            "source_processing": {}
        }
    
    def _process_collected_data_with_tracking(self, collected_data: Dict[str, Any], keyword: str) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """Process collected data with complete item tracking"""
        
        cleaned_data = {}
        total_input = 0
        total_output = 0
        seen_items = set()
        item_id_counter = 1
        
        start_time = datetime.now()
        
        for source, source_data in collected_data.items():
            if not isinstance(source_data, dict) or "items" not in source_data:
                continue
                
            items = source_data["items"]
            if not isinstance(items, list):
                continue
            
            self.logger.info(f"Processing {len(items)} items from {source}")
            
            source_input = len(items)
            source_cleaned_items = []
            
            for item in items:
                total_input += 1
                
                # Check if item should be removed
                if self._is_empty_or_meaningless(item):
                    self.processing_stats["cleaning_actions"]["empty_items_removed"] += 1
                    continue
                
                if self._is_duplicate(item, seen_items):
                    self.processing_stats["cleaning_actions"]["duplicates_removed"] += 1
                    continue
                
                # Clean item with complete tracking
                cleaned_item, cleaning_log = self._clean_item_with_tracking(
                    item, source, item_id_counter, keyword
                )
                
                source_cleaned_items.append(cleaned_item)
                total_output += 1
                item_id_counter += 1
            
            # Store cleaned source data
            cleaned_data[source] = {
                "items": source_cleaned_items,
                "source_summary": {
                    "input_count": source_input,
                    "output_count": len(source_cleaned_items),
                    "retention_rate": round(len(source_cleaned_items) / source_input * 100, 2) if source_input > 0 else 0
                }
            }
            
            self.processing_stats["source_processing"][source] = {
                "input": source_input,
                "output": len(source_cleaned_items),
                "removed": source_input - len(source_cleaned_items)
            }
        
        end_time = datetime.now()
        processing_time_ms = int((end_time - start_time).total_seconds() * 1000)
        
        processing_summary = {
            "output_items": total_output,
            "processing_time_ms": processing_time_ms
        }
        
        return cleaned_data, processing_summary
    
    def _clean_item_with_tracking(self, item: Dict[str, Any], source: str, item_id: int, keyword: str) -> Tuple[Dict[str, Any], List[str]]:
        """Clean individual item with complete tracking"""
        
        # Generate unique item ID
        v1_item_id = f"v1_{source}_{item_id:06d}"
        v0_source_id = f"v0_{source}_{item_id:06d}"  # Assume V0 had this ID
        
        cleaned_item = {
            "item_id": v1_item_id,
            "v0_source_id": v0_source_id,
            "cleaned_data": {},
            "cleaning_log": []
        }
        
        all_cleaning_logs = []
        
        # Clean text fields
        for field in ["title", "description", "summary"]:
            if field in item:
                cleaned_text, cleaning_log = self._clean_text(item[field])
                cleaned_item["cleaned_data"][field] = cleaned_text
                all_cleaning_logs.extend(cleaning_log)
        
        # Copy other fields as-is
        for field in ["link", "date", "source", "price", "image", "lprice", "hprice", "mallName"]:
            if field in item:
                cleaned_item["cleaned_data"][field] = item[field]
        
        # Add expansion tracking if available
        for field in ["expanded_from", "expansion_type", "group_name", "source_ingredient"]:
            if field in item:
                cleaned_item["cleaned_data"][field] = item[field]
        
        # Add processing metadata
        cleaned_item["cleaning_log"] = list(set(all_cleaning_logs))  # Remove duplicates
        cleaned_item["processing_metadata"] = {
            "source": source,
            "keyword": keyword,
            "processed_at": datetime.now().isoformat(),
            "cleaning_score": self._calculate_item_cleaning_score(all_cleaning_logs)
        }
        
        return cleaned_item, all_cleaning_logs
    
    def _clean_text(self, text: str) -> Tuple[str, List[str]]:
        """Clean text with detailed logging"""
        if not text or not isinstance(text, str):
            return "", []
        
        original_len = len(text)
        cleaned = text
        cleaning_log = []
        
        # Remove HTML tags
        if '<' in cleaned and '>' in cleaned:
            cleaned = re.sub(r'<[^>]+>', '', cleaned)
            if len(cleaned) != original_len:
                cleaning_log.append("HTML tags removed")
                self.processing_stats["cleaning_actions"]["html_tags_cleaned"] += 1
        
        # Clean special characters
        original_len = len(cleaned)
        cleaned = re.sub(r'[^\w가-힣\s.,!?()-]', ' ', cleaned)
        if len(cleaned) != original_len:
            cleaning_log.append("Special characters cleaned")
            self.processing_stats["cleaning_actions"]["special_chars_cleaned"] += 1
        
        # Fix encoding issues
        try:
            if '\\u' in cleaned or '\\x' in cleaned:
                cleaned = cleaned.encode().decode('unicode_escape')
                cleaning_log.append("Encoding fixed")
                self.processing_stats["cleaning_actions"]["encoding_fixed"] += 1
        except:
            pass
        
        # Normalize whitespace
        original_cleaned = cleaned
        cleaned = ' '.join(cleaned.split())
        if cleaned != original_cleaned:
            cleaning_log.append("Whitespace normalized")
            self.processing_stats["cleaning_actions"]["whitespace_normalized"] += 1
        
        return cleaned, cleaning_log
    
    def _is_empty_or_meaningless(self, item: Dict[str, Any]) -> bool:
        """Check if item is empty or meaningless"""
        title = item.get("title", "").strip()
        
        # Empty title
        if not title:
            return True
        
        # Very short title
        if len(title) < 3:
            return True
        
        # Meaningless patterns
        meaningless_patterns = [
            r'^[.,!?\s]*$',
            r'^[\d\s]*$',
            r'^[^\w가-힣]*$'
        ]
        
        for pattern in meaningless_patterns:
            if re.match(pattern, title):
                return True
        
        return False
    
    def _is_duplicate(self, item: Dict[str, Any], seen_items: set) -> bool:
        """Check if item is duplicate"""
        title = item.get("title", "").strip()
        link = item.get("link", "").strip()
        
        # Create unique key
        unique_key = f"{title}|{link}"
        
        if unique_key in seen_items:
            return True
        
        seen_items.add(unique_key)
        return False
    
    def _calculate_item_cleaning_score(self, cleaning_log: List[str]) -> float:
        """Calculate cleaning score for individual item"""
        base_score = 1.0
        
        # Deduct for each cleaning action (indicates lower original quality)
        score_deduction = {
            "HTML tags removed": 0.1,
            "Special characters cleaned": 0.05,
            "Encoding fixed": 0.15,
            "Whitespace normalized": 0.02
        }
        
        for action in cleaning_log:
            base_score -= score_deduction.get(action, 0.01)
        
        return max(0.0, round(base_score, 3))
    
    def _assess_cleaning_quality(self, retention_rate: float) -> Dict[str, Any]:
        """Assess overall cleaning quality"""
        
        quality_indicators = {
            "retention_rate": retention_rate,
            "quality_level": "high" if retention_rate >= 90 else "medium" if retention_rate >= 70 else "low",
            "data_completeness": "good" if retention_rate >= 85 else "acceptable" if retention_rate >= 70 else "poor",
            "cleaning_effectiveness": self._calculate_cleaning_effectiveness()
        }
        
        return quality_indicators
    
    def _calculate_cleaning_effectiveness(self) -> float:
        """Calculate cleaning effectiveness score"""
        actions = self.processing_stats["cleaning_actions"]
        total_actions = sum(actions.values())
        
        if total_actions == 0:
            return 1.0  # Perfect score if no cleaning needed
        
        # Weight different cleaning actions
        weighted_score = (
            actions["duplicates_removed"] * 0.3 +
            actions["empty_items_removed"] * 0.3 +
            actions["encoding_fixed"] * 0.2 +
            actions["html_tags_cleaned"] * 0.1 +
            actions["special_chars_cleaned"] * 0.05 +
            actions["whitespace_normalized"] * 0.05
        )
        
        return round(min(1.0, weighted_score / total_actions), 3)
    
    def _generate_level1_ai_hints(self, retention_rate: float, processing_stats: Dict[str, Any], level0_metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Generate AI analysis hints for Level1"""
        
        ai_hints = {
            "data_quality": "high" if retention_rate >= 90 else "medium" if retention_rate >= 70 else "low",
            "recommended_analysis": [],
            "confidence_level": retention_rate / 100,
            "processing_assessment": "clean" if processing_stats["cleaning_actions"]["duplicates_removed"] < 10 else "moderate",
            "next_processing_suitability": "excellent" if retention_rate >= 85 else "good" if retention_rate >= 70 else "limited"
        }
        
        # Add analysis recommendations based on data characteristics
        if retention_rate >= 85:
            ai_hints["recommended_analysis"].extend(["trend_analysis", "sentiment_analysis", "clustering"])
        if retention_rate >= 70:
            ai_hints["recommended_analysis"].extend(["keyword_analysis", "frequency_analysis"])
        
        # Add domain-specific recommendations
        level0_hints = level0_metadata.get("ai_analysis_hints", [])
        if "ingredient_focused" in level0_hints:
            ai_hints["recommended_analysis"].extend(["efficacy_analysis", "scientific_categorization"])
        if "commerce_focused" in level0_hints:
            ai_hints["recommended_analysis"].extend(["price_analysis", "market_trend_analysis"])
        
        return ai_hints
    
    def _generate_next_level_recommendations(self, output_items: int, retention_rate: float, processing_stats: Dict[str, Any]) -> List[str]:
        """Generate recommendations for next processing levels"""
        recommendations = []
        
        # Always recommend Level2 if data quality is acceptable
        if retention_rate >= 60:
            recommendations.append("level2_indexing")
        
        # Recommend Level3 for sufficient data volume
        if output_items >= 1000:
            recommendations.append("level3_caching")
        
        # Recommend Level4 for high-quality, large datasets
        if output_items >= 2000 and retention_rate >= 80:
            recommendations.append("level4_insights")
        
        # Add specific processing recommendations
        if processing_stats["cleaning_actions"]["duplicates_removed"] > 50:
            recommendations.append("duplicate_monitoring_needed")
        
        if retention_rate < 70:
            recommendations.append("data_source_review_needed")
        
        return recommendations
    
    def _get_output_path(self, keyword: str) -> str:
        """Generate output path for Level1 file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = Path("D:/구매대행분석/data/processed/naver/level1_cleaned/2025-08-17")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        return str(output_dir / f"{timestamp}_level1_{keyword}.json")
