"""
V-Series Path Manager
Manages paths for v0-v4 processors with date-based folder structure
"""

import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, List


class NaverVSeriesPathManager:
    """Path management for v-series processors"""
    
    def __init__(self):
        self.base_dir = Path("D:/구매대행분석/data")
        
        # Raw data paths (input)
        self.raw_dir = self.base_dir / "raw/naver/basic/integrated"
        
        # V-series processed data paths (output)
        self.processed_dir = self.base_dir / "processed/naver"
        
        # V-series level definitions (603 format)
        self.v_series_paths = {
            'level0': self.processed_dir / "level0_raw_integrated",
            'level1': self.processed_dir / "level1_cleaned",
            'level2': self.processed_dir / "level2_indexed", 
            'level3': self.processed_dir / "level3_cached",
            'level4': self.processed_dir / "level4_insights"
        }
        
        # Create base directories
        self._create_base_directories()
    
    def _create_base_directories(self):
        """Create base directories for v-series"""
        for path in self.v_series_paths.values():
            path.mkdir(parents=True, exist_ok=True)
    
    def get_date_folder(self, date_str: Optional[str] = None) -> str:
        """Get date folder string (YYYY-MM-DD format)
        
        Args:
            date_str: Optional date string, uses today if None
            
        Returns:
            Date string in YYYY-MM-DD format
        """
        if date_str:
            return date_str
        return datetime.now().strftime("%Y-%m-%d")
    
    def get_input_path(self, v_level: str, date_str: Optional[str] = None) -> Path:
        """Get input path for v-series processor
        
        Args:
            v_level: 'level0', 'level1', 'level2', 'level3', 'level4'
            date_str: Optional date string
            
        Returns:
            Input path for the processor
        """
        if v_level == 'level0':
            # level0 reads from raw integrated
            return self.raw_dir
        elif v_level == 'level1':
            # level1 reads from level0
            return self.v_series_paths['level0']
        elif v_level == 'level2':
            # level2 reads from level1
            date_folder = self.get_date_folder(date_str)
            return self.v_series_paths['level1'] / date_folder
        elif v_level == 'level3':
            # level3 reads from level1 and level2
            date_folder = self.get_date_folder(date_str)
            return {
                'level1': self.v_series_paths['level1'] / date_folder,
                'level2': self.v_series_paths['level2'] / date_folder
            }
        elif v_level == 'level4':
            # level4 reads from all previous levels
            date_folder = self.get_date_folder(date_str)
            return {
                'level0': self.v_series_paths['level0'],
                'level1': self.v_series_paths['level1'] / date_folder,
                'level2': self.v_series_paths['level2'] / date_folder,
                'level3': self.v_series_paths['level3'] / date_folder
            }
        else:
            raise ValueError(f"Invalid v_level: {v_level}")
    
    def get_output_path(self, v_level: str, date_str: Optional[str] = None, 
                       create_dir: bool = True) -> Path:
        """Get output path for v-series processor with date folder
        
        Args:
            v_level: 'v0', 'v1', 'v2', 'v3', 'v4'
            date_str: Optional date string, uses today if None
            create_dir: Whether to create directory if not exists
            
        Returns:
            Output path with date folder
        """
        if v_level not in self.v_series_paths:
            raise ValueError(f"Invalid v_level: {v_level}")
        
        date_folder = self.get_date_folder(date_str)
        output_path = self.v_series_paths[v_level] / date_folder
        
        if create_dir:
            output_path.mkdir(parents=True, exist_ok=True)
        
        return output_path
    
    def get_filename_pattern(self, v_level: str, keyword: str, 
                           timestamp: Optional[str] = None) -> str:
        """Generate filename pattern for v-series files
        
        Args:
            v_level: 'v0', 'v1', 'v2', 'v3', 'v4'
            keyword: Target keyword
            timestamp: Optional timestamp, generates if None
            
        Returns:
            Formatted filename
        """
        if not timestamp:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Clean keyword for filename (ASCII only)
        clean_keyword = "".join(c for c in keyword if c.isalnum() or c in "_-")
        
        return f"{timestamp}_{v_level}_{clean_keyword}.json"
    
    def find_latest_file(self, v_level: str, keyword: Optional[str] = None,
                        date_str: Optional[str] = None) -> Optional[Path]:
        """Find latest file for given v_level and keyword
        
        Args:
            v_level: 'v0', 'v1', 'v2', 'v3', 'v4'
            keyword: Optional keyword filter
            date_str: Optional date filter
            
        Returns:
            Latest file path or None if not found
        """
        if v_level == 'v0':
            search_path = self.v_series_paths['v0']
        else:
            date_folder = self.get_date_folder(date_str)
            search_path = self.v_series_paths[v_level] / date_folder
        
        if not search_path.exists():
            return None
        
        # Search pattern
        if keyword:
            clean_keyword = "".join(c for c in keyword if c.isalnum() or c in "_-")
            pattern = f"*{v_level}*{clean_keyword}*.json"
        else:
            pattern = f"*{v_level}*.json"
        
        files = list(search_path.glob(pattern))
        if not files:
            return None
        
        # Return latest file by modification time
        return max(files, key=lambda x: x.stat().st_mtime)
    
    def list_available_dates(self, v_level: str) -> List[str]:
        """List available date folders for v_level
        
        Args:
            v_level: 'v0', 'v1', 'v2', 'v3', 'v4'
            
        Returns:
            List of date strings
        """
        base_path = self.v_series_paths[v_level]
        if not base_path.exists():
            return []
        
        date_folders = []
        for item in base_path.iterdir():
            if item.is_dir() and len(item.name) == 10 and item.name.count('-') == 2:
                date_folders.append(item.name)
        
        return sorted(date_folders)
    
    def get_file_info(self, file_path: Path) -> Dict:
        """Get file information for v-series file
        
        Args:
            file_path: Path to v-series file
            
        Returns:
            Dictionary with file information
        """
        if not file_path.exists():
            return {"exists": False}
        
        stat = file_path.stat()
        
        return {
            "exists": True,
            "path": str(file_path),
            "size": stat.st_size,
            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "filename": file_path.name,
            "parent_dir": file_path.parent.name
        }


# Global instance for easy import
# Global instance for backward compatibility
naver_v_path_manager = NaverVSeriesPathManager()


if __name__ == "__main__":
    # Test the path manager
    manager = VSeriesPathManager()
    
    print("V-Series Path Manager Test")
    print("=" * 40)
    
    # Test output paths
    for level in ['v0', 'v1', 'v2', 'v3', 'v4']:
        output_path = manager.get_output_path(level)
        print(f"{level}: {output_path}")
    
    # Test filename generation
    filename = manager.get_filename_pattern('v1', '탈모관리성분')
    print(f"Sample filename: {filename}")
    
    # Test input paths
    for level in ['v1', 'v2']:
        input_path = manager.get_input_path(level)
        print(f"{level} input: {input_path}")
