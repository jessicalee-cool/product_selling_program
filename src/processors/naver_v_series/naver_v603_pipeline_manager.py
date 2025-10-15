"""
603 Format Auto Pipeline Manager
Automatically process Raw → Level0 → Level1 → Level2 → Level3 → Level4
"""

import json
import os
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

from utils.common.logging_utils import get_logger


@dataclass
class PipelineResult:
    """Pipeline processing result"""
    keyword: str
    success: bool
    completed_levels: List[str]
    output_files: Dict[str, str]
    processing_time_seconds: float
    error_message: Optional[str] = None


class NaverV603PipelineManager:
    """603 Format Auto Pipeline Manager"""
    
    def __init__(self):
        self.logger = get_logger('NaverV.Pipeline603')
        self.pipeline_processors = {}
        self._initialize_processors()
    
    def _initialize_processors(self):
        """Initialize all 603 format processors"""
        try:
            from src.processors.naver_v_series.naver_v0_processor_603 import NaverV0Processor
            from src.processors.naver_v_series.naver_v1_processor_603 import NaverV1Processor
            
            self.pipeline_processors = {
                'v0': NaverV0Processor(),
                'v1': NaverV1Processor()
                # v2, v3, v4 will be added as we implement them
            }
            
            self.logger.info("603 Pipeline processors initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize processors: {str(e)}")
            raise
    
    def process_single_keyword(self, raw_file_path: str, keyword: str) -> PipelineResult:
        """Process a single keyword through the complete pipeline"""
        
        start_time = time.time()
        result = PipelineResult(
            keyword=keyword,
            success=False,
            completed_levels=[],
            output_files={},
            processing_time_seconds=0
        )
        
        try:
            self.logger.info(f"Starting 603 pipeline for keyword: {keyword}")
            
            current_file = raw_file_path
            
            # Level 0: Raw → Level0
            if 'v0' in self.pipeline_processors:
                self.logger.info(f"Processing Level0 for {keyword}")
                level0_file = self.pipeline_processors['v0'].process_file(current_file, keyword)
                
                result.completed_levels.append('level0')
                result.output_files['level0'] = level0_file
                current_file = level0_file
                
                self.logger.info(f"Level0 completed: {level0_file}")
            
            # Level 1: Level0 → Level1  
            if 'v1' in self.pipeline_processors:
                self.logger.info(f"Processing Level1 for {keyword}")
                level1_file = self.pipeline_processors['v1'].process_file(current_file, keyword)
                
                result.completed_levels.append('level1')
                result.output_files['level1'] = level1_file
                current_file = level1_file
                
                self.logger.info(f"Level1 completed: {level1_file}")
            
            # TODO: Add Level2, Level3, Level4 when implemented
            
            result.success = True
            end_time = time.time()
            result.processing_time_seconds = round(end_time - start_time, 2)
            
            self.logger.info(f"603 Pipeline completed for {keyword} in {result.processing_time_seconds}s")
            self.logger.info(f"Completed levels: {', '.join(result.completed_levels)}")
            
            return result
            
        except Exception as e:
            end_time = time.time()
            result.processing_time_seconds = round(end_time - start_time, 2)
            result.error_message = str(e)
            
            self.logger.error(f"Pipeline failed for {keyword}: {str(e)}")
            return result
    
    def process_raw_directory(self, raw_directory: str) -> List[PipelineResult]:
        """Process all raw files in a directory through the pipeline"""
        
        try:
            raw_path = Path(raw_directory)
            if not raw_path.exists():
                raise FileNotFoundError(f"Raw directory not found: {raw_directory}")
            
            # Find all integrated JSON files
            raw_files = list(raw_path.glob("*_naver_integrated_*.json"))
            
            if not raw_files:
                self.logger.warning(f"No raw integrated files found in {raw_directory}")
                return []
            
            self.logger.info(f"Found {len(raw_files)} raw files to process")
            
            results = []
            
            for raw_file in raw_files:
                try:
                    # Extract keyword from filename
                    filename = raw_file.name
                    if "_naver_integrated_" in filename:
                        keyword = filename.split("_naver_integrated_")[1].replace(".json", "")
                    else:
                        keyword = "unknown"
                    
                    # Process through pipeline
                    result = self.process_single_keyword(str(raw_file), keyword)
                    results.append(result)
                    
                    if result.success:
                        self.logger.info(f"✅ {keyword}: {len(result.completed_levels)} levels completed")
                    else:
                        self.logger.error(f"❌ {keyword}: Failed - {result.error_message}")
                    
                except Exception as e:
                    self.logger.error(f"Failed to process {raw_file}: {e}")
                    continue
            
            # Generate summary report
            self._generate_pipeline_report(results)
            
            return results
            
        except Exception as e:
            self.logger.error(f"Failed to process directory {raw_directory}: {e}")
            return []
    
    def process_today_raw_data(self) -> List[PipelineResult]:
        """Process today's raw data automatically"""
        
        today = datetime.now().strftime("%Y-%m-%d")
        raw_directory = f"D:/구매대행분석/data/raw/naver/basic/integrated/{today}"
        
        self.logger.info(f"Auto-processing today's raw data: {today}")
        
        return self.process_raw_directory(raw_directory)
    
    def monitor_and_auto_process(self, check_interval_seconds: int = 300, max_runtime_hours: int = 24):
        """Monitor raw data directory and auto-process new files
        
        Args:
            check_interval_seconds: Time interval between file checks (default: 300s)
            max_runtime_hours: Maximum runtime before auto-stop (default: 24h)
        """
        
        self.logger.info(f"Starting auto-monitor mode (check every {check_interval_seconds}s, max runtime: {max_runtime_hours}h)")
        
        last_processed_files = set()
        start_time = time.time()
        max_runtime_seconds = max_runtime_hours * 3600
        
        while True:
            try:
                # Check runtime limit
                elapsed_time = time.time() - start_time
                if elapsed_time > max_runtime_seconds:
                    self.logger.info(f"Maximum runtime ({max_runtime_hours}h) reached, stopping monitor")
                    break
                
                today = datetime.now().strftime("%Y-%m-%d")
                raw_directory = f"D:/구매대행분석/data/raw/naver/basic/integrated/{today}"
                
                raw_path = Path(raw_directory)
                if raw_path.exists():
                    current_files = set(f.name for f in raw_path.glob("*_naver_integrated_*.json"))
                    new_files = current_files - last_processed_files
                    
                    if new_files:
                        self.logger.info(f"Found {len(new_files)} new raw files to process")
                        
                        for new_file in new_files:
                            try:
                                raw_file_path = raw_path / new_file
                                keyword = new_file.split("_naver_integrated_")[1].replace(".json", "")
                                
                                self.logger.debug(f"Auto-processing new file: {keyword}")
                                result = self.process_single_keyword(str(raw_file_path), keyword)
                                
                                if result.success:
                                    self.logger.info(f"✅ Auto-processing completed: {keyword}")
                                else:
                                    self.logger.error(f"❌ Auto-processing failed: {keyword}")
                                
                            except Exception as e:
                                self.logger.error(f"Failed to auto-process {new_file}: {e}")
                        
                        last_processed_files = current_files
                    else:
                        # No new files found - use debug level to reduce log noise
                        self.logger.debug(f"No new files found, waiting {check_interval_seconds}s...")
                
                time.sleep(check_interval_seconds)
                
            except KeyboardInterrupt:
                self.logger.info("Auto-monitor stopped by user")
                break
            except Exception as e:
                self.logger.error(f"Auto-monitor error: {e}")
                time.sleep(check_interval_seconds)
    
    def _generate_pipeline_report(self, results: List[PipelineResult]):
        """Generate pipeline processing report"""
        
        total_keywords = len(results)
        successful_keywords = sum(1 for r in results if r.success)
        failed_keywords = total_keywords - successful_keywords
        
        total_time = sum(r.processing_time_seconds for r in results)
        avg_time = total_time / total_keywords if total_keywords > 0 else 0
        
        self.logger.info(f"\n=== 603 Pipeline Report ===")
        self.logger.info(f"Total keywords processed: {total_keywords}")
        self.logger.info(f"Successful: {successful_keywords}")
        self.logger.info(f"Failed: {failed_keywords}")
        self.logger.info(f"Success rate: {successful_keywords/total_keywords*100:.1f}%")
        self.logger.info(f"Total processing time: {total_time:.2f}s")
        self.logger.info(f"Average time per keyword: {avg_time:.2f}s")
        
        # Level completion statistics
        level_stats = {}
        for result in results:
            for level in result.completed_levels:
                level_stats[level] = level_stats.get(level, 0) + 1
        
        self.logger.info(f"Level completion stats:")
        for level, count in level_stats.items():
            self.logger.info(f"  {level}: {count}/{total_keywords} ({count/total_keywords*100:.1f}%)")
        
        # Failed keywords details
        if failed_keywords > 0:
            self.logger.info(f"Failed keywords:")
            for result in results:
                if not result.success:
                    self.logger.info(f"  - {result.keyword}: {result.error_message}")
    
    def get_pipeline_status(self) -> Dict[str, Any]:
        """Get current pipeline status"""
        
        status = {
            "available_processors": list(self.pipeline_processors.keys()),
            "total_levels": len(self.pipeline_processors),
            "pipeline_ready": len(self.pipeline_processors) >= 2,  # At least v0, v1
            "timestamp": datetime.now().isoformat()
        }
        
        return status


# Convenience functions for direct use
def process_keyword_through_603_pipeline(raw_file_path: str, keyword: str) -> PipelineResult:
    """Process a single keyword through 603 pipeline"""
    manager = NaverV603PipelineManager()
    return manager.process_single_keyword(raw_file_path, keyword)


def process_todays_data_through_603_pipeline() -> List[PipelineResult]:
    """Process today's data through 603 pipeline"""
    manager = NaverV603PipelineManager()
    return manager.process_today_raw_data()


def start_603_auto_monitor(check_interval_seconds: int = 300):
    """Start auto-monitoring for new raw data"""
    manager = NaverV603PipelineManager()
    manager.monitor_and_auto_process(check_interval_seconds)
