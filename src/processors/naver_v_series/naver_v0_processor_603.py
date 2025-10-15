"""
Naver V0 Processor - 603 Complete Format Implementation
Role: Raw + AI Metadata (Level0 = Raw + AI 메타데이터)
Input: Raw integrated data
Output: Level0 with complete AI analysis hints and processing recommendations
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List

from utils.common.logging_utils import get_logger


class NaverV0Processor:
    """603 Format - Level0: Raw + Complete AI Metadata"""
    
    def __init__(self):
        self.logger = get_logger('NaverV.v0')
        
    def process_file(self, raw_file_path: str, keyword: str) -> str:
        """Process raw file to Level0 format with complete 603 structure"""
        
        try:
            self.logger.info(f"Processing raw file: {raw_file_path}")
            
            # Load raw data
            with open(raw_file_path, 'r', encoding='utf-8') as f:
                raw_data = json.load(f)
            
            self.logger.info(f"Input loaded: {raw_file_path}")
            self.logger.info("Starting v0 processing: Raw to Level0 conversion")
            
            # Generate Level0 structure according to 603 format
            level0_data = self._create_603_level0_structure(raw_data, keyword)
            
            # Save output
            output_path = self._get_output_path(keyword)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(level0_data, f, ensure_ascii=False, indent=2)
            
            total_items = level0_data.get("_level0_metadata", {}).get("total_items", 0)
            self.logger.info(f"V0 processing completed: {total_items} items processed")
            self.logger.info(f"Output saved: {output_path}")
            
            return output_path
            
        except Exception as e:
            self.logger.error(f"V0 processing failed: {str(e)}")
            raise
    
    def _create_603_level0_structure(self, raw_data: Dict[str, Any], keyword: str) -> Dict[str, Any]:
        """Create complete 603 Level0 structure"""
        
        # Calculate source statistics
        sources_info = raw_data.get("sources_information", {})
        source_stats = {}
        for source, info in sources_info.items():
            source_stats[source] = info.get("count", 0)
        
        total_items = sum(source_stats.values())
        
        # Generate comprehensive AI analysis hints
        ai_hints = self._generate_603_ai_analysis_hints(raw_data, source_stats, keyword)
        
        # Create 603 Level0 structure
        level0_structure = {
            # 603 Level0 Header
            "level": "level0",
            "version": "1.0",
            "timestamp": datetime.now().isoformat(),
            
            # 603 Level0 Metadata
            "_level0_metadata": {
                "total_items": total_items,
                "sources_detail": source_stats,
                "completeness_score": self._calculate_completeness_score(sources_info),
                "ai_analysis_hints": ai_hints,
                "processing_hints": self._generate_processing_hints(total_items, ai_hints),
                "analysis_timestamp": datetime.now().isoformat(),
                "keyword_characteristics": self._analyze_keyword_characteristics(raw_data, keyword),
                "data_quality_indicators": self._assess_data_quality(raw_data, source_stats)
            },
            
            # 603 Source Information
            "source_info": {
                "input_type": "raw_integrated", 
                "processor": "NaverV0Processor",
                "processing_time": datetime.now().isoformat(),
                "raw_file_metadata": {
                    "original_keyword": keyword,
                    "collection_timestamp": raw_data.get("collection_metadata", {}).get("timestamp", ""),
                    "successful_sources": len([s for s, info in sources_info.items() if info.get("status") == "success"]),
                    "total_sources": len(sources_info)
                }
            }
        }
        
        # Add all original raw data (완전 보존)
        level0_structure.update({
            "expansion_info": raw_data.get("expansion_info", {}),
            "_VERIFICATION_GUIDE": raw_data.get("_VERIFICATION_GUIDE", {}),
            "success": raw_data.get("success", False),
            "schema_version": raw_data.get("schema_version", ""),
            "summary": raw_data.get("summary", {}),
            "sources_information": raw_data.get("sources_information", {}),
            "items_index": raw_data.get("items_index", []),
            "collected_data": raw_data.get("collected_data", {}),
            "error_details": raw_data.get("error_details", {}),
            "collection_metadata": raw_data.get("collection_metadata", {}),
            "related_categories": raw_data.get("related_categories", []),
            "mapping_confidence": raw_data.get("mapping_confidence", 0.0),
            "metadata": raw_data.get("metadata", {}),
            "api_module": raw_data.get("api_module", ""),
            "service_type": raw_data.get("service_type", "")
        })
        
        return level0_structure
    
    def _generate_603_ai_analysis_hints(self, raw_data: Dict[str, Any], source_stats: Dict[str, int], keyword: str) -> List[str]:
        """Generate comprehensive AI analysis hints according to 603 format"""
        hints = []
        
        total_items = sum(source_stats.values())
        
        # Data volume analysis
        if total_items > 20000:
            hints.append("large_dataset")
            hints.append("comprehensive_analysis_possible")
        elif total_items > 5000:
            hints.append("medium_dataset")
            hints.append("substantial_analysis_possible")
        else:
            hints.append("small_dataset")
            hints.append("focused_analysis_recommended")
        
        # Source diversity analysis
        active_sources = len([s for s, count in source_stats.items() if count > 0])
        if active_sources >= 7:
            hints.append("high_source_diversity")
            hints.append("cross_platform_validation_possible")
        elif active_sources >= 5:
            hints.append("medium_source_diversity")
            hints.append("multi_platform_analysis_possible")
        else:
            hints.append("low_source_diversity")
            hints.append("platform_specific_focus_needed")
        
        # Content type analysis from expansion info
        expansion_info = raw_data.get("expansion_info", {})
        expansion_type = expansion_info.get("type", "unknown")
        
        if expansion_type == "ingredient":
            hints.extend([
                "ingredient_focused",
                "health_beauty_domain",
                "scientific_analysis_applicable",
                "efficacy_based_categorization_possible"
            ])
        elif expansion_type == "keyword_expansion":
            hints.extend([
                "keyword_focused", 
                "broad_topic_coverage",
                "semantic_analysis_applicable",
                "trend_analysis_suitable"
            ])
        else:
            hints.extend([
                "general_content",
                "flexible_analysis_approach_needed",
                "content_type_detection_required"
            ])
        
        # AI processing readiness
        if total_items >= 1000:
            hints.append("ai_ready_sufficient_data")
            hints.append("machine_learning_applicable")
        else:
            hints.append("ai_ready_limited_data")
            hints.append("rule_based_analysis_recommended")
        
        # Source quality assessment
        high_quality_sources = ["trend", "datalab", "shopping_insight"]
        high_quality_count = sum(1 for source in high_quality_sources if source_stats.get(source, 0) > 0)
        
        if high_quality_count >= 3:
            hints.extend(["high_quality_sources", "authoritative_data_available"])
        elif high_quality_count >= 2:
            hints.extend(["medium_quality_sources", "mixed_authority_data"])
        else:
            hints.extend(["basic_quality_sources", "community_driven_data"])
        
        # Keyword-specific hints
        if "성분" in keyword or "ingredient" in keyword.lower():
            hints.extend(["scientific_terminology_present", "efficacy_analysis_possible"])
        if "관리" in keyword:
            hints.extend(["care_focused_content", "solution_oriented_analysis"])
        if "구매대행" in keyword:
            hints.extend(["commerce_focused", "price_trend_analysis_applicable"])
        
        return list(set(hints))  # Remove duplicates
    
    def _generate_processing_hints(self, total_items: int, ai_hints: List[str]) -> List[str]:
        """Generate processing recommendations for next levels"""
        hints = ["level1"]  # Always recommend level1
        
        # Recommend levels based on data characteristics
        if total_items >= 1000:
            hints.extend(["level2", "level3"])
        
        if "high_quality_sources" in ai_hints:
            hints.append("level4")
            
        if "ingredient_focused" in ai_hints:
            hints.extend(["scientific_categorization", "efficacy_analysis"])
            
        if "large_dataset" in ai_hints:
            hints.extend(["batch_processing_recommended", "parallel_analysis_suitable"])
        
        return hints
    
    def _analyze_keyword_characteristics(self, raw_data: Dict[str, Any], keyword: str) -> Dict[str, Any]:
        """Analyze keyword characteristics for AI guidance"""
        expansion_info = raw_data.get("expansion_info", {})
        
        characteristics = {
            "keyword": keyword,
            "expansion_type": expansion_info.get("type", "none"),
            "domain_indicators": [],
            "complexity_level": "medium",
            "analysis_approach": "standard"
        }
        
        # Domain detection
        if "성분" in keyword or "ingredient" in keyword.lower():
            characteristics["domain_indicators"].extend(["health", "beauty", "science"])
            characteristics["analysis_approach"] = "scientific"
        
        if "관리" in keyword:
            characteristics["domain_indicators"].extend(["care", "solution"])
            characteristics["analysis_approach"] = "problem_solving"
            
        if "구매대행" in keyword:
            characteristics["domain_indicators"].extend(["commerce", "international"])
            characteristics["analysis_approach"] = "business"
        
        # Complexity assessment
        if expansion_info.get("expanded_count", 0) > 100:
            characteristics["complexity_level"] = "high"
        elif expansion_info.get("expanded_count", 0) < 20:
            characteristics["complexity_level"] = "low"
        
        return characteristics
    
    def _assess_data_quality(self, raw_data: Dict[str, Any], source_stats: Dict[str, int]) -> Dict[str, Any]:
        """Assess data quality indicators"""
        
        total_items = sum(source_stats.values())
        successful_sources = len([s for s, count in source_stats.items() if count > 0])
        
        quality_indicators = {
            "data_completeness": min(successful_sources / 8 * 100, 100),  # Max 8 sources
            "volume_adequacy": "sufficient" if total_items >= 1000 else "limited" if total_items >= 100 else "minimal",
            "source_reliability": "high" if source_stats.get("datalab", 0) > 0 and source_stats.get("trend", 0) > 0 else "medium",
            "content_diversity": "high" if successful_sources >= 6 else "medium" if successful_sources >= 4 else "low"
        }
        
        return quality_indicators
    
    def _calculate_completeness_score(self, sources_info: Dict[str, Any]) -> float:
        """Calculate completeness score based on successful sources"""
        if not sources_info:
            return 0.0
        
        successful_count = len([info for info in sources_info.values() if info.get("status") == "success"])
        total_count = len(sources_info)
        
        return round(successful_count / total_count * 100, 1)
    
    def _get_output_path(self, keyword: str) -> str:
        """Generate output path for Level0 file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = Path("D:/구매대행분석/data/processed/naver/level0_raw_integrated/2025-08-17")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        return str(output_dir / f"{timestamp}_level0_{keyword}.json")
