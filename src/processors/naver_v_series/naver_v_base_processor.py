"""
Naver V-Series Base Processor
Common functionality for all naver v-series processors (v0-v4)
"""

import json
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List

# Import naver v-series specific utilities
from .naver_v_series_path_manager import NaverVSeriesPathManager


class NaverVBaseProcessor(ABC):
    """Base class for all naver v-series processors"""
    
    def __init__(self, processor_name: str):
        self.processor_name = processor_name
        self.path_manager = NaverVSeriesPathManager()
        self.logger = self._setup_logger()
        
    def _setup_logger(self) -> logging.Logger:
        """Setup naver v-series specific logger"""
        logger = logging.getLogger(f"naver_v_series.{self.processor_name}")
        
        # Only add handler if not already added
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                f'%(asctime)s - NaverV.{self.processor_name} - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            logger.setLevel(logging.INFO)
            
        return logger
    
    def create_hybrid_metadata(self, 
                             source_file: str,
                             source_metadata: Dict[str, Any],
                             processing_summary: Dict[str, Any],
                             verification_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create hybrid metadata structure (original + verification)"""
        return {
            "source_file": source_file,
            "source_original_metadata": source_metadata,
            f"{self.processor_name}_verification": {
                **verification_data,
                "verification_timestamp": datetime.now().isoformat(),
                "processor_version": "1.0"
            },
            "processing_summary": processing_summary
        }
    
    def validate_input_data(self, data: Dict[str, Any]) -> bool:
        """Validate input data structure"""
        required_fields = ["collected_data"]
        
        for field in required_fields:
            if field not in data:
                self.logger.error(f"Missing required field: {field}")
                return False
                
        return True
    
    def validate_output_data(self, data: Dict[str, Any]) -> bool:
        """Validate output data structure"""
        required_fields = ["level", "version", "timestamp", "source_info"]
        
        for field in required_fields:
            if field not in data:
                self.logger.error(f"Missing required output field: {field}")
                return False
                
        return True
    
    def save_output(self, 
                   output_data: Dict[str, Any], 
                   keyword: str, 
                   date_str: Optional[str] = None) -> str:
        """Save output data to appropriate naver v-series path"""
        try:
            # Validate output data
            if not self.validate_output_data(output_data):
                raise ValueError("Output data validation failed")
            
            # Get output path and filename (603 format)
            output_path = self.path_manager.get_output_path(
                v_level=output_data["level"], 
                date_str=date_str
            )
            filename = self.path_manager.get_filename_pattern(
                v_level=output_data["level"],
                keyword=keyword,
                timestamp=datetime.now().strftime("%Y%m%d_%H%M%S")
            )
            
            full_path = output_path / filename
            
            # Save file
            with open(full_path, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"Output saved: {full_path}")
            return str(full_path)
            
        except Exception as e:
            self.logger.error(f"Failed to save output: {e}")
            raise
    
    def load_input(self, file_path: str) -> Dict[str, Any]:
        """Load input data from file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if not self.validate_input_data(data):
                raise ValueError("Input data validation failed")
                
            self.logger.info(f"Input loaded: {file_path}")
            return data
            
        except Exception as e:
            self.logger.error(f"Failed to load input: {e}")
            raise
    
    def get_processing_statistics(self, 
                                input_data: Dict[str, Any], 
                                output_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate processing statistics"""
        try:
            input_collected = input_data.get("collected_data", {})
            output_collected = output_data.get("collected_data_processed", 
                                             output_data.get("collected_data", {}))
            
            input_total = sum(len(items) if isinstance(items, list) else 0 
                            for items in input_collected.values())
            output_total = sum(len(items) if isinstance(items, list) else 0 
                             for items in output_collected.values())
            
            return {
                "input_items": input_total,
                "output_items": output_total,
                "processed_items": output_total,
                "retention_rate": round((output_total / input_total * 100), 2) if input_total > 0 else 0,
                "processing_timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to calculate statistics: {e}")
            return {
                "input_items": 0,
                "output_items": 0,
                "processed_items": 0,
                "retention_rate": 0,
                "processing_timestamp": datetime.now().isoformat(),
                "error": str(e)
            }
    
    @abstractmethod
    def process_data(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process input data - must be implemented by subclasses"""
        pass
    
    def run(self, input_file: str, keyword: str, date_str: Optional[str] = None) -> str:
        """Main execution method for naver v-series processors"""
        try:
            self.logger.info(f"Starting {self.processor_name} processing")
            
            # Load input data
            input_data = self.load_input(input_file)
            
            # Process data
            output_data = self.process_data(input_data)
            
            # Save output
            output_file = self.save_output(output_data, keyword, date_str)
            
            # Log completion
            stats = self.get_processing_statistics(input_data, output_data)
            self.logger.info(f"Processing completed: {stats['retention_rate']}% retention")
            
            return output_file
            
        except Exception as e:
            self.logger.error(f"Processing failed: {e}")
            raise
