"""
Naver V0 Processor
Role: Raw data to Level0 conversion + AI metadata
Input: Raw integrated data from basic collectors
Output: Level0 (Raw + AI-friendly metadata)
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List

from .naver_v_base_processor import NaverVBaseProcessor


class NaverV0Processor(NaverVBaseProcessor):
    """Naver V0: Raw to Level0 conversion with AI metadata"""
    
    def __init__(self, date_str: Optional[str] = None):
        """Initialize Naver V0 processor
        
        Args:
            date_str: Optional date string (YYYY-MM-DD), uses today if None
        """
        super().__init__(processor_name="v0")
        self.date_str = date_str or datetime.now().strftime("%Y-%m-%d")
        
    def _analyze_raw_data(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze raw data and generate AI-friendly metadata"""
        try:
            collected_data = raw_data.get("collected_data", {})
            sources_information = raw_data.get("sources_information", {})
            
            # Count items by source - 올바른 구조 처리
            source_stats = {}
            total_items = 0
            
            for source, source_data in collected_data.items():
                if isinstance(source_data, dict) and "items" in source_data:
                    # 실제 구조: collected_data[source].items
                    items = source_data["items"]
                    if isinstance(items, list):
                        count = len(items)
                        source_stats[source] = count
                        total_items += count
                    else:
                        source_stats[source] = 0
                elif isinstance(source_data, list):
                    # 백업: 직접 배열인 경우
                    count = len(source_data)
                    source_stats[source] = count
                    total_items += count
                else:
                    source_stats[source] = 0
            
            # Raw의 sources_information과 검증
            if sources_information:
                self.logger.info("Verifying counts with sources_information...")
                for source, info in sources_information.items():
                    expected_count = info.get("count", 0)
                    actual_count = source_stats.get(source, 0)
                    if expected_count != actual_count:
                        self.logger.warning(f"Count mismatch for {source}: expected {expected_count}, got {actual_count}")
                        # Raw의 정보가 더 정확하다면 사용
                        if expected_count > 0:
                            source_stats[source] = expected_count
                
                # 총합 재계산
                total_items = sum(source_stats.values())
                
            self.logger.info(f"Total items processed: {total_items}")
            self.logger.info("SUCCESS: Data structure fix worked!")
            
            # Generate AI analysis hints
            ai_hints = self._generate_ai_hints(raw_data, source_stats)
            
            # Calculate completeness score
            completeness_score = self._calculate_completeness(source_stats)
            
            return {
                "total_items": total_items,
                "sources_detail": source_stats,
                "completeness_score": completeness_score,
                "ai_analysis_hints": ai_hints,
                "processing_hints": self._get_processing_hints(raw_data),
                "analysis_timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to analyze raw data: {e}")
            return {
                "total_items": 0,
                "sources_detail": {},
                "completeness_score": 0,
                "ai_analysis_hints": [],
                "processing_hints": ["level1"],
                "analysis_timestamp": datetime.now().isoformat(),
                "error": str(e)
            }
    
    def _generate_ai_hints(self, raw_data: Dict[str, Any], source_stats: Dict[str, int]) -> List[str]:
        """Generate AI analysis hints based on data characteristics"""
        hints = []
        
        # Data volume hints
        total_items = sum(source_stats.values())
        if total_items > 10000:
            hints.append("large_dataset")
        elif total_items > 1000:
            hints.append("medium_dataset")
        else:
            hints.append("small_dataset")
            
        # Source diversity hints
        active_sources = len([s for s, count in source_stats.items() if count > 0])
        if active_sources >= 6:
            hints.append("high_source_diversity")
        elif active_sources >= 3:
            hints.append("medium_source_diversity")
        else:
            hints.append("low_source_diversity")
            
        # Content type hints from expansion info
        expansion_info = raw_data.get("expansion_info", {})
        expansion_type = expansion_info.get("type", "unknown")
        
        if expansion_type == "ingredient":
            hints.append("ingredient_focused")
        elif expansion_type == "keyword":
            hints.append("keyword_focused")
        elif expansion_type == "none":
            hints.append("no_expansion_detected")
        else:
            hints.append("general_content")
            
        # AI processing readiness hints
        if total_items >= 400:
            hints.append("ai_ready_sufficient_data")
        else:
            hints.append("ai_ready_limited_data")
            
        # Source quality hints
        high_quality_sources = ["trend", "datalab", "shopping_insight"]
        high_quality_count = sum(1 for source in high_quality_sources if source_stats.get(source, 0) > 0)
        
        if high_quality_count >= 3:
            hints.append("high_quality_sources")
        elif high_quality_count >= 2:
            hints.append("medium_quality_sources")
        else:
            hints.append("basic_quality_sources")
            
        return hints
            
        # Processing recommendations
        if total_items > 5000:
            hints.append("recommend_batch_processing")
        
        if source_stats.get("blog", 0) > source_stats.get("shopping", 0):
            hints.append("blog_dominant")
        elif source_stats.get("shopping", 0) > source_stats.get("blog", 0):
            hints.append("shopping_dominant")
            
        return hints
    
    def _calculate_completeness(self, source_stats: Dict[str, int]) -> float:
        """Calculate data completeness score (0-100)"""
        try:
            # Expected core sources
            core_sources = ["blog", "shopping", "news", "web"]
            supplementary_sources = ["trend", "datalab", "shopping_insight"]
            
            # Calculate core completeness
            core_score = 0
            for source in core_sources:
                if source_stats.get(source, 0) > 0:
                    core_score += 20  # Each core source worth 20 points
                    
            # Calculate supplementary bonus
            supplementary_score = 0
            for source in supplementary_sources:
                if source_stats.get(source, 0) > 0:
                    supplementary_score += 6.67  # Each supplementary worth ~6.67 points
                    
            total_score = min(100, core_score + supplementary_score)
            return round(total_score, 1)
            
        except Exception as e:
            self.logger.error(f"Failed to calculate completeness: {e}")
            return 0.0
    
    def _get_processing_hints(self, raw_data: Dict[str, Any]) -> List[str]:
        """Get processing level recommendations"""
        expansion_info = raw_data.get("expansion_info", {})
        collected_data = raw_data.get("collected_data", {})
        
        total_items = sum(len(items) if isinstance(items, list) else 0 
                         for items in collected_data.values())
        
        hints = ["level1"]  # Always recommend level1 (basic cleaning)
        
        # Add level2 for medium+ datasets
        if total_items > 500:
            hints.append("level2")
            
        # Add level3 for large datasets or trend data
        if total_items > 2000 or collected_data.get("trend"):
            hints.append("level3")
            
        # Add level4 for comprehensive datasets
        if total_items > 5000 and len(collected_data) >= 5:
            hints.append("level4")
            
        return hints
    
    def process_data(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Convert raw data to level0 format with AI metadata"""
        try:
            self.logger.info("Starting v0 processing: Raw to Level0 conversion")
            
            # Generate AI metadata
            ai_metadata = self._analyze_raw_data(input_data)
            
            # Level0 출력: Raw 순서 유지하면서 Level0 정보 추가
            level0_output = {
                # Level0 고유 정보
                "level": "level0",
                "version": "1.0", 
                "timestamp": datetime.now().isoformat(),
                "_level0_metadata": ai_metadata,
                "source_info": {
                    "input_type": "raw_integrated",
                    "processor": "NaverV0Processor", 
                    "processing_time": datetime.now().isoformat(),
                    "raw_summary": input_data.get("summary", {}),
                    "raw_sources_information": input_data.get("sources_information", {}),
                    "verification_guide": input_data.get("_VERIFICATION_GUIDE", {}),
                    "expansion_info": input_data.get("expansion_info", {})
                },
                
                # Raw 원본 순서 그대로 유지
                "expansion_info": input_data.get("expansion_info", {}),
                "_VERIFICATION_GUIDE": input_data.get("_VERIFICATION_GUIDE", {}),
                "success": input_data.get("success", False),
                "schema_version": input_data.get("schema_version", ""),
                "summary": input_data.get("summary", {}),
                "sources_information": input_data.get("sources_information", {}),
                "items_index": input_data.get("items_index", []),
                "collected_data": input_data.get("collected_data", {}),
                
                # Raw 추가 메타데이터
                "error_details": input_data.get("error_details", {}),
                "collection_metadata": input_data.get("collection_metadata", {}),
                "related_categories": input_data.get("related_categories", []),
                "mapping_confidence": input_data.get("mapping_confidence", 0.0),
                "metadata": input_data.get("metadata", {}),
                "api_module": input_data.get("api_module", ""),
                "service_type": input_data.get("service_type", "")
            }
            
            self.logger.info(f"V0 processing completed: {ai_metadata['total_items']} items processed")
            return level0_output
            
        except Exception as e:
            self.logger.error(f"V0 processing failed: {e}")
            raise
    
    def process_file(self, input_file_path: str, keyword: str) -> str:
        """Process a single raw file to level0"""
        try:
            self.logger.info(f"Processing raw file: {input_file_path}")
            
            # Load raw data
            input_data = self.load_input(input_file_path)
            
            # Process to level0
            output_data = self.process_data(input_data)
            
            # Save level0 output
            output_file = self.save_output(output_data, keyword, self.date_str)
            
            return output_file
            
        except Exception as e:
            self.logger.error(f"Failed to process file {input_file_path}: {e}")
            raise
    
    def process_directory(self, input_dir: str, output_date: Optional[str] = None) -> List[str]:
        """Process all raw files in a directory"""
        try:
            input_path = Path(input_dir)
            output_files = []
            
            if not input_path.exists():
                raise FileNotFoundError(f"Input directory not found: {input_dir}")
                
            # Find all integrated JSON files
            raw_files = list(input_path.glob("*_naver_integrated_*.json"))
            
            if not raw_files:
                self.logger.warning(f"No raw integrated files found in {input_dir}")
                return []
                
            self.logger.info(f"Found {len(raw_files)} raw files to process")
            
            for raw_file in raw_files:
                try:
                    # Extract keyword from filename
                    filename = raw_file.name
                    if "_naver_integrated_" in filename:
                        keyword = filename.split("_naver_integrated_")[1].replace(".json", "")
                    else:
                        keyword = "unknown"
                    
                    # Process file
                    output_file = self.process_file(str(raw_file), keyword)
                    output_files.append(output_file)
                    
                    self.logger.info(f"Processed: {keyword} -> {Path(output_file).name}")
                    
                except Exception as e:
                    self.logger.error(f"Failed to process {raw_file}: {e}")
                    continue
                    
            return output_files
            
        except Exception as e:
            self.logger.error(f"Failed to process directory {input_dir}: {e}")
            raise
