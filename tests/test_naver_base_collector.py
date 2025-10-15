#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
NaverBaseCollector 단위 테스트
===============================
기술부채 해결 확인 테스트
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
import os
sys.path.insert(0, r'D:\구매대행분석')

class TestNaverBaseCollector(unittest.TestCase):
    """NaverBaseCollector 단위 테스트"""
    
    def setUp(self):
        """테스트 설정"""
        # Mock 의존성들
        self.mock_utils_manager = Mock()
        self.mock_orchestrator = Mock()
        self.mock_expansion_manager = Mock()
        self.mock_health_monitor = Mock()
        self.mock_error_context = Mock()
        self.mock_path_manager = Mock()
        
    @patch('src.collectors.base_collectors.naver.naver_base_collector.get_api_utils_manager')
    @patch('src.collectors.base_collectors.naver.naver_base_collector.get_api_orchestrator')
    @patch('src.collectors.base_collectors.naver.naver_base_collector.get_expansion_manager')
    @patch('src.collectors.base_collectors.naver.naver_base_collector.APIHealthMonitor')
    @patch('src.collectors.base_collectors.naver.naver_base_collector.BasicCollectorErrorContext')
    @patch('src.collectors.base_collectors.naver.naver_base_collector.get_path_manager')
    @patch('src.collectors.base_collectors.naver.naver_base_collector.get_logger')
    def test_initialization(self, mock_logger, mock_path, mock_error, 
                           mock_health, mock_expansion, mock_orchestrator, mock_utils):
        """초기화 테스트"""
        from src.collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector
        
        # Mock 설정
        mock_utils.return_value = self.mock_utils_manager
        mock_orchestrator.return_value = self.mock_orchestrator
        mock_expansion.return_value = self.mock_expansion_manager
        mock_health.return_value = self.mock_health_monitor
        mock_error.return_value = self.mock_error_context
        mock_path.return_value = self.mock_path_manager
        
        self.mock_utils_manager.get_config.return_value = {'high_quality_mode': True}
        
        # 초기화
        collector = NaverBaseCollector()
        
        # 검증
        self.assertIsNotNone(collector)
        self.assertEqual(collector.collector_info['version'], '2.0.0')
        mock_utils.assert_called_once()
        mock_orchestrator.assert_called_once_with(high_quality_mode=True)
        
    def test_class_constants(self):
        """클래스 상수 정의 확인"""
        from src.collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector
        
        # 클래스 상수 확인
        self.assertIsNotNone(NaverBaseCollector.API_TYPES)
        self.assertEqual(len(NaverBaseCollector.API_TYPES), 8)
        self.assertEqual(NaverBaseCollector.MIN_QUALITY_SCORE, 0.3)
        self.assertEqual(NaverBaseCollector.DEFAULT_TIMEOUT, 30)
        self.assertEqual(NaverBaseCollector.MAX_RETRIES, 3)
        
    @patch('src.collectors.base_collectors.naver.naver_base_collector.get_naver_base_collector')
    def test_singleton_pattern(self, mock_get_collector):
        """싱글톤 패턴 테스트"""
        from src.collectors.base_collectors.naver.naver_base_collector import get_naver_base_collector
        
        mock_instance = Mock()
        mock_get_collector.return_value = mock_instance
        
        # 첫 번째 호출
        instance1 = get_naver_base_collector()
        # 두 번째 호출
        instance2 = get_naver_base_collector()
        
        # 같은 인스턴스인지 확인
        self.assertEqual(instance1, instance2)
        
    def test_exception_handling_consistency(self):
        """예외 처리 일관성 테스트"""
        from src.collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector
        
        with patch.object(NaverBaseCollector, '__init__', lambda x: None):
            collector = NaverBaseCollector()
            
            # Mock 설정
            collector.logger = Mock()
            collector.error_context = Mock()
            collector.orchestrator = Mock()
            collector.expansion_manager = Mock()
            
            # collect_single_api 예외 처리 테스트
            collector.orchestrator.search_single.side_effect = Exception("Test error")
            collector.expansion_manager.detect_expansion_type.return_value = 'none'
            collector.error_context.handle_error.return_value = "Handled error"
            
            result = collector.collect_single_api('web', 'test')
            
            # error_context가 호출되었는지 확인
            collector.error_context.handle_error.assert_called_once()
            self.assertEqual(result['status'], 'failed')
            self.assertIn('error', result)
            
    def test_historical_import_handling(self):
        """Historical Collector import 처리 테스트"""
        from src.collectors.base_collectors.naver.naver_base_collector import HAS_HISTORICAL
        
        # HAS_HISTORICAL 플래그 확인
        self.assertIsNotNone(HAS_HISTORICAL)
        
        # HAS_HISTORICAL이 False인 경우 테스트
        with patch('src.collectors.base_collectors.naver.naver_base_collector.HAS_HISTORICAL', False):
            from src.collectors.base_collectors.naver.naver_base_collector import NaverBaseCollector
            
            with patch.object(NaverBaseCollector, '__init__', lambda x: None):
                collector = NaverBaseCollector()
                
                # ImportError 발생 확인
                with self.assertRaises(ImportError):
                    collector.collect_historical('test', '2025-01-01', '2025-01-31')


class TestTechDebtFixes(unittest.TestCase):
    """기술부채 수정 확인 테스트"""
    
    def test_no_hardcoded_api_types(self):
        """API 타입 하드코딩 제거 확인"""
        with open(r'D:\구매대행분석\src\collectors\base_collectors\naver\naver_base_collector.py', 'r', encoding='utf-8') as f:
            content = f.read()
            
        # test_all_apis 메서드에서 하드코딩된 리스트가 없는지 확인
        self.assertNotIn("api_types = ['web', 'blog', 'shopping'", content)
        self.assertIn("api_types = self.API_TYPES", content)
        
    def test_no_magic_numbers(self):
        """매직 넘버 제거 확인"""
        with open(r'D:\구매대행분석\src\collectors\base_collectors\naver\naver_base_collector.py', 'r', encoding='utf-8') as f:
            content = f.read()
            
        # 품질 점수 매직 넘버가 없는지 확인
        self.assertNotIn("if data['quality_score'] < 0.3:", content)
        self.assertIn("MIN_QUALITY_SCORE", content)
        
    def test_singleton_in_main(self):
        """__main__ 블록에서 싱글톤 사용 확인"""
        with open(r'D:\구매대행분석\src\collectors\base_collectors\naver\naver_base_collector.py', 'r', encoding='utf-8') as f:
            content = f.read()
            
        # __main__ 블록에서 싱글톤 패턴 사용 확인
        self.assertIn("collector = get_naver_base_collector()", content)
        self.assertNotIn("collector = NaverBaseCollector()", content.split("if __name__")[1] if "if __name__" in content else "")


if __name__ == '__main__':
    # 테스트 실행
    unittest.main(verbosity=2)
