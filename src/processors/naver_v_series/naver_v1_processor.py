"""
Naver V1 Processor for v-series Pipeline
Role: Basic Cleaning ONLY (NO quality assessment) - 603 Format
Input: level0 (Raw + AI metadata)
Output: level1 (Cleaned data + processing history)
"""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List
import traceback

from .naver_v_base_processor import NaverVBaseProcessor


class NaverV1Processor(NaverVBaseProcessor):
    """Naver V1: Basic cleaning without quality assessment - 603 Format"""
    
    def __init__(self, date_str: Optional[str] = None):
        """Initialize Naver V1 processor
        
        Args:
            date_str: Optional date string (YYYY-MM-DD), uses today if None
        """
        super().__init__(processor_name="v1")
        self.date_str = date_str or datetime.now().strftime("%Y-%m-%d")
        
        # V1 specific paths using path manager (inherited from NaverVBaseProcessor)
        self.input_path = self.path_manager.get_input_path('level1')
        self.output_path = self.path_manager.get_output_path('level1', self.date_str)
        
        # Processing counters
        self.processing_stats = {
            "input_items": 0,
            "output_items": 0,
            "removed_items": 0,
            "cleaning_actions": {
                "duplicates_removed": 0,
                "encoding_fixed": 0,
                "empty_titles_removed": 0,
                "html_tags_removed": 0,
                "special_chars_cleaned": 0
            }
        }
    
    def _clean_text(self, text: str) -> tuple[str, List[str]]:
        """Clean text data and return cleaning log"""
        if not text or not isinstance(text, str):
            return "", []
        
        cleaned = text
        cleaning_log = []
        
        # Remove HTML tags
        original_len = len(cleaned)
        cleaned = re.sub(r'<[^>]+>', '', cleaned)
        if len(cleaned) != original_len:
            cleaning_log.append("HTML tags removed")
            self.processing_stats["cleaning_actions"]["html_tags_removed"] += 1
        
        # Clean special characters
        original_len = len(cleaned)
        cleaned = re.sub(r'[^\w\s가-힣.,!?()-]', ' ', cleaned)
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
        
        # Clean whitespace
        cleaned = ' '.join(cleaned.split())
        
        return cleaned, cleaning_log
    
    def _is_empty_or_meaningless(self, item: Dict[str, Any]) -> bool:
        """Check if item is empty or meaningless"""
        title = item.get("title", "").strip()
        description = item.get("description", "").strip()
        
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
    
    def _clean_item(self, item: Dict[str, Any]) -> tuple[Dict[str, Any], List[str]]:
        """Clean individual item and return cleaning log"""
        cleaned_item = {}
        all_cleaning_logs = []
        
        # Clean each field
        for field in ["title", "description", "summary"]:
            if field in item:
                cleaned_text, cleaning_log = self._clean_text(item[field])
                cleaned_item[field] = cleaned_text
                all_cleaning_logs.extend(cleaning_log)
        
        # Copy other fields as-is
        for field in ["link", "date", "source", "price", "image"]:
            if field in item:
                cleaned_item[field] = item[field]
        
        return cleaned_item, list(set(all_cleaning_logs))  # Remove duplicates
    
    def process_data(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process level0 data to level1 format (603 structure)"""
        try:
            self.logger.info("Starting v1 processing: Level0 to Level1 conversion")
            
            # Reset processing stats
            self.processing_stats = {
                "input_items": 0,
                "output_items": 0,
                "removed_items": 0,
                "cleaning_actions": {
                    "duplicates_removed": 0,
                    "encoding_fixed": 0,
                    "empty_titles_removed": 0,
                    "html_tags_removed": 0,
                    "special_chars_cleaned": 0
                }
            }
            
            # Process collected data
            collected_data_cleaned = {}
            
            for source_name, source_data in input_data.get("collected_data", {}).items():
                if isinstance(source_data, dict) and "items" in source_data:
                    items = source_data["items"]
                    cleaned_items = []
                    seen_items = set()
                    
                    self.logger.info(f"Processing {len(items)} items from {source_name}")
                    
                    for idx, item in enumerate(items):
                        self.processing_stats["input_items"] += 1
                        
                        # Check for empty or meaningless items
                        if self._is_empty_or_meaningless(item):
                            self.processing_stats["removed_items"] += 1
                            self.processing_stats["cleaning_actions"]["empty_titles_removed"] += 1
                            continue
                        
                        # Check for duplicates
                        if self._is_duplicate(item, seen_items):
                            self.processing_stats["removed_items"] += 1
                            self.processing_stats["cleaning_actions"]["duplicates_removed"] += 1
                            continue
                        
                        # Clean the item
                        cleaned_item, cleaning_log = self._clean_item(item)
                        
                        # Create 603 format item with tracking
                        cleaned_item_603 = {
                            "item_id": f"level1_{source_name}_{len(cleaned_items) + 1:03d}",
                            "level0_source_id": f"level0_{source_name}_{idx:03d}",
                            "cleaned_data": cleaned_item,
                            "cleaning_log": cleaning_log
                        }
                        
                        cleaned_items.append(cleaned_item_603)
                        self.processing_stats["output_items"] += 1
                    
                    # Update source data structure
                    collected_data_cleaned[source_name] = {
                        "items": cleaned_items,
                        "source_summary": {
                            "total_processed": len(items),
                            "items_retained": len(cleaned_items),
                            "items_removed": len(items) - len(cleaned_items)
                        }
                    }
                else:
                    # Non-item data (like trends, datalab)
                    collected_data_cleaned[source_name] = source_data
            
            # Create level1 output structure (603 format)
            level1_output = {
                "level": "level1",
                "version": "1.0",
                "timestamp": datetime.now().isoformat(),
                
                "source_info": {
                    "level0_file": input_data.get("source_info", {}).get("input_type", "unknown"),
                    "level0_metadata": input_data.get("_level0_metadata", {})
                },
                
                "processing_summary": {
                    "input_items": self.processing_stats["input_items"],
                    "output_items": self.processing_stats["output_items"],
                    "removed_items": self.processing_stats["removed_items"],
                    "retention_rate": round((self.processing_stats["output_items"] / self.processing_stats["input_items"] * 100), 2) if self.processing_stats["input_items"] > 0 else 0,
                    "cleaning_actions": self.processing_stats["cleaning_actions"]
                },
                
                "collected_data_cleaned": collected_data_cleaned,
                
                "ai_analysis_hints": {
                    "data_quality": "high" if self.processing_stats["output_items"] > 1000 else "medium" if self.processing_stats["output_items"] > 100 else "low",
                    "recommended_analysis": ["trend_analysis", "sentiment_analysis"] if self.processing_stats["output_items"] > 500 else ["basic_analysis"],
                    "confidence_level": round(self.processing_stats["output_items"] / (self.processing_stats["input_items"] + 1), 3)
                }
            }
            
            retention_rate = round((self.processing_stats["output_items"] / self.processing_stats["input_items"] * 100), 2) if self.processing_stats["input_items"] > 0 else 0
            self.logger.info(f"V1 processing completed: {retention_rate}% retention rate")
            return level1_output
            
        except Exception as e:
            self.logger.error(f"V1 processing failed: {e}")
            raise
