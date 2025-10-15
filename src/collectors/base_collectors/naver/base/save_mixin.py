"""
개별 API 저장 기능 Mixin
- 모든 개별 API가 데이터를 저장할 수 있도록 지원
- BaseNaverAPI와 함께 사용

작성일: 2024-12-26
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
import sys
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv('D:/구매대행분석/deployment_settings/.env')

# deployment_settings 사용
sys.path.insert(0, 'D:/구매대행분석')
from deployment_settings.settings import get_path_manager

# DateManager 추가
from utils.common.date_manager import get_default_end_date
from deployment_settings.settings import get_path_manager


class SaveDataMixin:
    """개별 API 데이터 저장 기능"""
    
    def save_api_data(
        self, 
        data: Dict[str, Any], 
        keyword: str,
        api_type: Optional[str] = None
    ) -> Optional[str]:
        """
        개별 API 데이터 저장
        
        Args:
            data: 저장할 데이터
            keyword: 검색 키워드
            api_type: API 타입 (기본값: self.api_type)
            
        Returns:
            저장된 파일 경로 또는 None
        """
        try:
            # API 타입 결정
            if not api_type:
                api_type = getattr(self, 'api_type', 'unknown')
            
            # PathManager 사용
            path_manager = get_path_manager()
            if not path_manager:
                self.logger.error("PathManager not available")
                return None
            
            # 저장 경로 생성
            # DateManager 사용 (기존 datetime.now() 대체)
            date_str = get_default_end_date()  # YYYY-MM-DD 형식
            base_path = Path(path_manager.get_path('source_paths', api_type, 'naver'))
            output_dir = base_path / 'basic' / date_str
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # 파일명 생성
            # 타임스탬프는 날짜 + 시간
            date_for_filename = date_str.replace('-', '')  # YYYYMMDD 형식
            time_str = datetime.now().strftime("%H%M%S")
            timestamp = f"{date_for_filename}_{time_str}"
            safe_keyword = "".join(c for c in keyword if c.isalnum() or c in (' ', '_', '-')).replace(' ', '_')
            filename = f"{timestamp}_naver_{api_type}_{safe_keyword}.json"
            filepath = output_dir / filename
            
            # 메타데이터 추가
            save_data = {
                "api_type": api_type,
                "keyword": keyword,
                "collected_at": datetime.now().isoformat(),
                "data": data
            }
            
            # JSON 저장
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            
            if hasattr(self, 'logger'):
                self.logger.info(f"[{api_type}] 데이터 저장 완료: {filepath}")
            else:
                print(f"[{api_type}] 데이터 저장 완료: {filepath}")
            
            return str(filepath)
            
        except Exception as e:
            if hasattr(self, 'logger'):
                self.logger.error(f"데이터 저장 실패: {str(e)}")
            else:
                print(f"데이터 저장 실패: {str(e)}")
            return None
    
    def save_if_enabled(
        self,
        data: Dict[str, Any],
        keyword: str
    ) -> Optional[str]:
        """
        설정에 따라 조건부 저장
        
        Args:
            data: 저장할 데이터
            keyword: 검색 키워드
            
        Returns:
            저장된 파일 경로 또는 None
        """
        # 환경 변수 확인
        save_individual = os.getenv('SAVE_INDIVIDUAL_API_DATA', 'true')
        
        if save_individual.lower() == 'true':
            return self.save_api_data(data, keyword)
        else:
            if hasattr(self, 'logger'):
                self.logger.debug("개별 API 저장 비활성화됨")
            return None
