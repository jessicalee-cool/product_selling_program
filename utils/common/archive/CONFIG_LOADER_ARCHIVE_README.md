## ConfigLoader 아카이브 정보

### 아카이브 날짜: 2024년 12월 26일

### 아카이브 이유
- PathManager와 기능 중복 (JSON 파일 로드/저장)
- 실제 사용률 매우 낮음 (5-10%)
- 대부분 import만 하고 실제 사용 안 함
- PathManager에 동일 기능 추가 완료

### PathManager 대체 방법
```python
# 기존 (ConfigLoader 사용)
from utils.common.config_loader import load_config
config = load_config('config/settings.json')

# 변경 후 (PathManager 사용)
from utils.common.path_manager import get_path_manager
path_manager = get_path_manager()
config = path_manager.load_json_config('config/settings.json')
```

### 영향받은 파일 목록
1. mapping_manager.py
2. category_mapper.py
3. cross_platform_mapper.py
4. demographics_mapper.py
5. price_range_mapper.py
6. search_config_provider.py
7. search_optimizer.py
8. hierarchy_manager.py
9. category_enhancer.py
10. settings_provider.py

### 복원 방법
필요시 다음 명령으로 복원 가능:
```
D:\구매대행분석\utils\common\archive\config_loader.py.archived_20241226
→ D:\구매대행분석\utils\common\config_loader.py
```

### 참고사항
- 백업 파일들은 수정하지 않음 (backups/ 폴더)
- 실제 운영 코드만 PathManager 사용으로 변경
- 캐싱 기능이 필요한 경우 별도 구현 필요
