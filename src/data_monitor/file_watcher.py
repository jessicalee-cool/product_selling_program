"""
파일 감지기 - 가장 기본적인 raw 데이터 폴더 감시
기존 시스템을 전혀 건드리지 않고 독립적으로 동작
"""

import os
import time
import json
from datetime import datetime
from pathlib import Path

class SimpleFileWatcher:
    """
    D:\구매대행분석\data\raw 폴더를 감시하여 
    새로 생성되는 파일을 감지하는 가장 단순한 감시기
    """
    
    def __init__(self):
        self.watch_path = Path("D:/구매대행분석/data/raw")
        self.known_files = set()
        self.start_time = datetime.now()
        print(f"[{self.start_time}] 파일 감시기 시작")
        print(f"감시 경로: {self.watch_path}")
        
    def scan_existing_files(self):
        """
        기존 파일들을 먼저 스캔하여 known_files에 추가
        (시작 시점 이후 생성되는 파일만 감지하기 위함)
        """
        if not self.watch_path.exists():
            print(f"경고: 감시 경로가 존재하지 않습니다: {self.watch_path}")
            return
            
        for file_path in self.watch_path.rglob("*.json"):
            self.known_files.add(str(file_path))
            
        print(f"기존 파일 {len(self.known_files)}개 스캔 완료")
    
    def check_new_files(self):
        """
        새로 생성된 파일이 있는지 확인
        """
        if not self.watch_path.exists():
            return []
            
        new_files = []
        current_files = set()
        
        for file_path in self.watch_path.rglob("*.json"):
            file_str = str(file_path)
            current_files.add(file_str)
            
            if file_str not in self.known_files:
                new_files.append(file_path)
                
        # known_files 업데이트
        self.known_files = current_files
        
        return new_files
    
    def get_file_info(self, file_path):
        """
        파일의 기본 정보 수집
        """
        try:
            stat = file_path.stat()
            return {
                "path": str(file_path),
                "size": stat.st_size,
                "created": datetime.fromtimestamp(stat.st_ctime),
                "modified": datetime.fromtimestamp(stat.st_mtime)
            }
        except Exception as e:
            return {
                "path": str(file_path),
                "error": str(e)
            }
    
    def watch_once(self):
        """
        한 번 감시 실행 (새 파일 확인)
        """
        new_files = self.check_new_files()
        
        if new_files:
            print(f"\n[{datetime.now()}] 새 파일 {len(new_files)}개 감지!")
            for file_path in new_files:
                info = self.get_file_info(file_path)
                print(f"  - {info['path']}")
                print(f"    크기: {info.get('size', 'unknown')} bytes")
                print(f"    생성: {info.get('created', 'unknown')}")
        
        return new_files
    
    def start_watching(self, interval=5):
        """
        지속적 감시 시작 (interval초마다 확인)
        """
        print(f"지속적 감시 시작 (간격: {interval}초)")
        print("중지하려면 Ctrl+C를 누르세요")
        
        try:
            while True:
                self.watch_once()
                time.sleep(interval)
        except KeyboardInterrupt:
            print(f"\n[{datetime.now()}] 감시 중지됨")

def test_file_watcher():
    """
    파일 감시기 테스트
    """
    print("=== 파일 감시기 테스트 ===")
    
    watcher = SimpleFileWatcher()
    watcher.scan_existing_files()
    
    print("\n현재 존재하는 새 파일 확인...")
    new_files = watcher.watch_once()
    
    if not new_files:
        print("현재 새로 생성된 파일이 없습니다.")
        print("파일 수집기를 실행하고 다시 확인해보세요.")
    
    return watcher

if __name__ == "__main__":
    test_file_watcher()
