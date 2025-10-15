"""
네이버 API 상태 모니터링 및 건강성 검사 시스템

이 모듈은 네이버 API 호출의 건강성을 모니터링하고,
잘못된 응답이나 시스템 문제를 조기에 감지합니다.
"""

import os
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from collections import defaultdict, deque

from utils.common.logging_utils import get_logger


class APIHealthMonitor:
    """API 건강성 모니터링 시스템"""
    
    def __init__(self, max_history_size: int = 1000):
        """
        모니터 초기화
        
        Args:
            max_history_size: 최대 이력 보관 개수
        """
        self.logger = get_logger(__name__)
        self.max_history_size = max_history_size
        
        # 호출 이력 저장
        self.call_history = deque(maxlen=max_history_size)
        
        # 통계 데이터
        self.stats = {
            "total_calls": 0,
            "success_calls": 0,
            "failed_calls": 0,
            "wrong_api_calls": 0,  # 잘못된 API 응답 횟수
            "validation_failures": 0,  # 검증 실패 횟수
            "avg_response_time": 0.0,
            "last_success_time": None,
            "last_failure_time": None
        }
        
        # 오류 패턴 분석
        self.error_patterns = defaultdict(int)
        self.wrong_api_patterns = defaultdict(int)
        
        # 알림 임계값
        self.alert_thresholds = {
            "failure_rate": 0.5,  # 50% 이상 실패 시 알림
            "wrong_api_rate": 0.1,  # 10% 이상 잘못된 API 응답 시 알림
            "consecutive_failures": 5,  # 연속 5회 실패 시 알림
            "response_time": 30.0  # 30초 이상 응답 시간 시 알림
        }
        
        self.logger.info("API 건강성 모니터 초기화 완료")
    
    def record_api_call(self, 
                       endpoint: str, 
                       success: bool, 
                       response_time: float,
                       error_type: Optional[str] = None,
                       response_structure: Optional[List[str]] = None,
                       is_wrong_api: bool = False) -> None:
        """
        API 호출 결과 기록
        
        Args:
            endpoint: API 엔드포인트
            success: 성공 여부
            response_time: 응답 시간 (초)
            error_type: 오류 타입 (실패 시)
            response_structure: 응답 구조 (키 목록)
            is_wrong_api: 잘못된 API 응답 여부
        """
        call_record = {
            "timestamp": datetime.now().isoformat(),
            "endpoint": endpoint,
            "success": success,
            "response_time": response_time,
            "error_type": error_type,
            "response_structure": response_structure,
            "is_wrong_api": is_wrong_api
        }
        
        # 이력에 추가
        self.call_history.append(call_record)
        
        # 통계 업데이트
        self.stats["total_calls"] += 1
        
        if success:
            self.stats["success_calls"] += 1
            self.stats["last_success_time"] = call_record["timestamp"]
        else:
            self.stats["failed_calls"] += 1
            self.stats["last_failure_time"] = call_record["timestamp"]
            
            if error_type:
                self.error_patterns[error_type] += 1
        
        if is_wrong_api:
            self.stats["wrong_api_calls"] += 1
            if response_structure:
                pattern = ",".join(sorted(response_structure))
                self.wrong_api_patterns[pattern] += 1
        
        # 평균 응답 시간 계산
        recent_calls = list(self.call_history)[-100:]  # 최근 100개 호출
        avg_time = sum(call["response_time"] for call in recent_calls) / len(recent_calls)
        self.stats["avg_response_time"] = avg_time
        
        # 알림 확인
        self._check_alerts()
    
    def _check_alerts(self) -> None:
        """알림 조건 확인 및 발송"""
        recent_calls = list(self.call_history)[-50:]  # 최근 50개 호출
        
        if len(recent_calls) < 10:  # 최소 10개 호출 필요
            return
        
        # 1. 실패율 확인
        failed_count = sum(1 for call in recent_calls if not call["success"])
        failure_rate = failed_count / len(recent_calls)
        
        if failure_rate > self.alert_thresholds["failure_rate"]:
            self._send_alert(
                "HIGH_FAILURE_RATE",
                f"높은 실패율 감지: {failure_rate:.1%} ({failed_count}/{len(recent_calls)})"
            )
        
        # 2. 잘못된 API 응답율 확인
        wrong_api_count = sum(1 for call in recent_calls if call.get("is_wrong_api", False))
        wrong_api_rate = wrong_api_count / len(recent_calls)
        
        if wrong_api_rate > self.alert_thresholds["wrong_api_rate"]:
            self._send_alert(
                "WRONG_API_RESPONSE",
                f"잘못된 API 응답 다발 감지: {wrong_api_rate:.1%} ({wrong_api_count}/{len(recent_calls)})"
            )
        
        # 3. 연속 실패 확인
        consecutive_failures = 0
        for call in reversed(recent_calls):
            if not call["success"]:
                consecutive_failures += 1
            else:
                break
        
        if consecutive_failures >= self.alert_thresholds["consecutive_failures"]:
            self._send_alert(
                "CONSECUTIVE_FAILURES",
                f"연속 {consecutive_failures}회 API 호출 실패"
            )
        
        # 4. 응답 시간 확인
        avg_response_time = self.stats["avg_response_time"]
        if avg_response_time > self.alert_thresholds["response_time"]:
            self._send_alert(
                "SLOW_RESPONSE",
                f"느린 응답 시간: 평균 {avg_response_time:.2f}초"
            )
    
    def _send_alert(self, alert_type: str, message: str) -> None:
        """알림 발송"""
        alert = {
            "timestamp": datetime.now().isoformat(),
            "type": alert_type,
            "message": message,
            "stats": self.get_current_stats()
        }
        
        # 로그에 기록
        self.logger.warning(f"🚨 API 건강성 알림 [{alert_type}]: {message}")
        
        # 알림 파일에 저장 (선택사항)
        try:
            # deployment_settings 필수 사용
            import sys
            if 'D:/구매대행분석' not in sys.path:
                sys.path.insert(0, 'D:/구매대행분석')
            from deployment_settings.settings import INSTALL_DIR
            alert_file = str(INSTALL_DIR / 'logs' / 'api_alerts.json')
            
            os.makedirs(os.path.dirname(alert_file), exist_ok=True)
            
            alerts = []
            if os.path.exists(alert_file):
                with open(alert_file, 'r', encoding='utf-8') as f:
                    alerts = json.load(f)
            
            alerts.append(alert)
            
            # 최대 1000개 알림만 보관
            if len(alerts) > 1000:
                alerts = alerts[-1000:]
            
            with open(alert_file, 'w', encoding='utf-8') as f:
                json.dump(alerts, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            self.logger.error(f"알림 저장 실패: {e}")
    
    def get_current_stats(self) -> Dict:
        """현재 통계 반환"""
        if self.stats["total_calls"] == 0:
            return self.stats.copy()
        
        stats = self.stats.copy()
        stats["success_rate"] = self.stats["success_calls"] / self.stats["total_calls"]
        stats["failure_rate"] = self.stats["failed_calls"] / self.stats["total_calls"] 
        stats["wrong_api_rate"] = self.stats["wrong_api_calls"] / self.stats["total_calls"]
        
        return stats
    
    def get_health_report(self) -> Dict:
        """건강성 보고서 생성"""
        stats = self.get_current_stats()
        recent_calls = list(self.call_history)[-100:]
        
        # 최근 패턴 분석
        recent_errors = defaultdict(int)
        recent_endpoints = defaultdict(int)
        
        for call in recent_calls:
            recent_endpoints[call["endpoint"]] += 1
            if call.get("error_type"):
                recent_errors[call["error_type"]] += 1
        
        return {
            "timestamp": datetime.now().isoformat(),
            "overall_stats": stats,
            "recent_activity": {
                "total_recent_calls": len(recent_calls),
                "endpoints": dict(recent_endpoints),
                "errors": dict(recent_errors)
            },
            "error_patterns": dict(self.error_patterns),
            "wrong_api_patterns": dict(self.wrong_api_patterns),
            "alert_thresholds": self.alert_thresholds,
            "health_status": self._determine_health_status(stats)
        }
    
    def _determine_health_status(self, stats: Dict) -> str:
        """전반적인 건강 상태 판단"""
        if stats["total_calls"] < 10:
            return "INSUFFICIENT_DATA"
        
        success_rate = stats.get("success_rate", 0)
        wrong_api_rate = stats.get("wrong_api_rate", 0)
        avg_response_time = stats.get("avg_response_time", 0)
        
        if (success_rate > 0.95 and 
            wrong_api_rate < 0.05 and 
            avg_response_time < 10.0):
            return "HEALTHY"
        elif (success_rate > 0.8 and 
              wrong_api_rate < 0.15 and 
              avg_response_time < 20.0):
            return "WARNING"
        else:
            return "CRITICAL"


# 전역 모니터 인스턴스
_health_monitor = None


def get_health_monitor() -> APIHealthMonitor:
    """건강성 모니터 싱글톤 인스턴스 반환"""
    global _health_monitor
    
    if _health_monitor is None:
        _health_monitor = APIHealthMonitor()
    
    return _health_monitor


def record_api_call(endpoint: str, 
                   success: bool, 
                   response_time: float,
                   error_type: Optional[str] = None,
                   response_structure: Optional[List[str]] = None,
                   is_wrong_api: bool = False) -> None:
    """API 호출 기록 (편의 함수)"""
    monitor = get_health_monitor()
    monitor.record_api_call(
        endpoint=endpoint,
        success=success,
        response_time=response_time,
        error_type=error_type,
        response_structure=response_structure,
        is_wrong_api=is_wrong_api
    )


def get_health_report() -> Dict:
    """건강성 보고서 조회 (편의 함수)"""
    monitor = get_health_monitor()
    return monitor.get_health_report()
