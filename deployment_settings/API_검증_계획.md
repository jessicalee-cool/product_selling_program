"""
개별 API 검증 시스템 구현 계획
작성일: 2024-12-26

=== 문제 ===
- 현재 개별 API는 저장 기능이 없음
- 통합 모듈만 데이터 저장
- 개별 API 검증 불가능

=== 해결 방안 ===

1. 로그 기반 검증 (주 솔루션)
   - 모든 API에 구조화된 로깅 추가
   - 성공/실패/데이터 품질 기록
   - 중앙 로그 분석 시스템

2. 디버그 모드 (보조 솔루션)
   - 환경 변수로 제어
   - 필요시만 개별 데이터 저장
   - 개발/테스트 환경용

=== 구현 예시 ===

# 1. deployment_settings/.env 수정
DEBUG_MODE=false  # true일 때만 개별 저장
SAVE_INDIVIDUAL_API_DATA=false

# 2. BaseNaverAPI에 디버그 저장 메서드 추가
def save_debug_data(self, data, keyword):
    if not os.getenv('SAVE_INDIVIDUAL_API_DATA') == 'true':
        return
    
    # 개별 API 폴더에 저장
    date_str = datetime.now().strftime("%Y-%m-%d")
    path = f"data/raw/naver/basic/{self.api_type}/{date_str}"
    filename = f"{keyword}_{self.api_type}.json"
    # 저장 로직...

# 3. 각 API에서 호출
class BlogAPI(BaseNaverAPI):
    def collect_with_metadata(self, keyword):
        data = self._collect()
        
        # 로깅 (항상)
        self.logger.info(f"수집 완료: {len(data['items'])}개")
        
        # 디버그 저장 (선택적)
        self.save_debug_data(data, keyword)
        
        return data

=== 장점 ===
1. 평소에는 통합 모듈만 저장 (효율적)
2. 문제 발생시 디버그 모드로 개별 검증
3. 로그로 실시간 모니터링
4. 저장 공간 낭비 없음

=== 실행 계획 ===
Phase 1: 로그 시스템 강화 (1일)
Phase 2: 디버그 모드 구현 (2일)
Phase 3: 테스트 및 검증 (1일)
"""