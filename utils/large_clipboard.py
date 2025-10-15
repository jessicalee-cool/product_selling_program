"""
대용량 클립보드 처리 유틸리티
클로드 대화 내용을 파일로 저장하여 클립보드 제한 우회
"""

import pyperclip
import tempfile
import os
from datetime import datetime

class LargeClipboard:
    def __init__(self):
        self.temp_dir = "D:\\구매대행분석\\temp_clipboard"
        if not os.path.exists(self.temp_dir):
            os.makedirs(self.temp_dir)
    
    def save_large_text(self, text, filename=None):
        """대용량 텍스트를 임시 파일로 저장"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"claude_conversation_{timestamp}.txt"
        
        filepath = os.path.join(self.temp_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(text)
            print(f"대화 내용이 저장되었습니다: {filepath}")
            return filepath
        except Exception as e:
            print(f"저장 실패: {e}")
            return None
    
    def load_from_file(self, filepath):
        """파일에서 텍스트 로드하여 클립보드에 복사"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 작은 청크로 나누어 클립보드에 복사
            chunk_size = 50000  # 50KB씩
            if len(content) > chunk_size:
                print(f"텍스트가 큽니다 ({len(content):,}자). 청크로 나누어 처리합니다.")
                chunks = [content[i:i+chunk_size] for i in range(0, len(content), chunk_size)]
                return chunks
            else:
                pyperclip.copy(content)
                print("클립보드에 복사 완료!")
                return [content]
                
        except Exception as e:
            print(f"로드 실패: {e}")
            return None

# 사용 예시
if __name__ == "__main__":
    clipboard = LargeClipboard()
    
    # 현재 클립보드 내용 확인
    current = pyperclip.paste()
    print(f"현재 클립보드 크기: {len(current):,}자")
    
    if len(current) > 60000:  # 60KB 이상이면 파일로 저장
        filepath = clipboard.save_large_text(current)
        print(f"대용량 텍스트를 파일로 저장했습니다: {filepath}")
