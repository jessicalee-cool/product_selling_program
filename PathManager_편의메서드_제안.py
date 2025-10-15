"""
PathManager 편의 메서드 추가 예시
- 분리 구조 유지하면서 사용 편의성 개선
"""

# ========== path_manager.py 개선안 ==========

class PathManager:
    # ... 기존 코드 ...
    
    def get_dated_path(
        self, 
        category: str, 
        api_type: str, 
        platform: str = 'naver',
        date_str: str = None,
        create_dir: bool = True
    ) -> str:
        """
        날짜가 포함된 전체 경로 반환 (편의 메서드)
        
        Args:
            category: 경로 카테고리 ('source_paths' 등)
            api_type: API 타입 ('blog', 'shopping' 등)
            platform: 플랫폼 ('naver', 'kakao' 등)
            date_str: 날짜 문자열 (없으면 DateManager 사용)
            create_dir: 디렉토리 자동 생성 여부
            
        Returns:
            날짜가 포함된 전체 경로
        """
        # 기본 경로 가져오기
        base_path = self.get_path(category, api_type, platform)
        
        # 날짜 처리 (DateManager 활용)
        if date_str is None:
            from utils.common.date_manager import get_default_end_date
            date_str = get_default_end_date()
        
        # 전체 경로 생성
        full_path = os.path.join(base_path, 'basic', date_str)
        
        # 디렉토리 생성 (옵션)
        if create_dir:
            os.makedirs(full_path, exist_ok=True)
        
        return full_path
    
    def get_timestamped_filename(
        self,
        keyword: str,
        api_type: str,
        platform: str = 'naver',
        extension: str = 'json'
    ) -> str:
        """
        타임스탬프가 포함된 파일명 생성
        
        Returns:
            예: "20241226_143052_naver_blog_패션.json"
        """
        from utils.common.date_manager import get_default_end_date
        from datetime import datetime
        
        # 날짜와 시간
        date_str = get_default_end_date().replace('-', '')
        time_str = datetime.now().strftime('%H%M%S')
        
        # 안전한 키워드 (파일명용)
        safe_keyword = "".join(
            c for c in keyword 
            if c.isalnum() or c in (' ', '_', '-')
        ).replace(' ', '_')
        
        # 파일명 생성
        filename = f"{date_str}_{time_str}_{platform}_{api_type}_{safe_keyword}.{extension}"
        
        return filename


# ========== 사용 예시 ==========

# 방법 1: 기존 분리 방식 (세밀한 제어) ✅
path_manager = get_path_manager()
date_manager = get_date_manager()

base_path = path_manager.get_path('source_paths', 'blog', 'naver')
date_str = date_manager.get_end_date()
full_path = f"{base_path}/basic/{date_str}"


# 방법 2: 편의 메서드 사용 (간편함) ✅
path_manager = get_path_manager()

# 날짜 포함 경로를 한 번에!
full_path = path_manager.get_dated_path(
    category='source_paths',
    api_type='blog',
    platform='naver',
    create_dir=True  # 폴더까지 자동 생성
)

# 파일명도 한 번에!
filename = path_manager.get_timestamped_filename(
    keyword='패션',
    api_type='blog'
)

# 최종 파일 경로
file_path = os.path.join(full_path, filename)
# 결과: D:\구매대행분석\data\raw\naver\basic\blog\2024-12-26\20241226_143052_naver_blog_패션.json
