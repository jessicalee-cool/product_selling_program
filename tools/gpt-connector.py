"""
GPT MCP Connector - 슈퍼에이전트 시스템
ChatGPT와 Claude 협업을 위한 연결 모듈
"""

import subprocess
import time
import json

class GPTConnector:
    def __init__(self):
        self.process_id = 10780  # ChatGPT 메인 창 ID
        self.connected = False
        
    def send_message(self, message):
        """GPT에 메시지 전송"""
        try:
            # PowerShell 스크립트 경로
            ps_script = r"D:\구매대행분석\tools\chatgpt-mcp\send_to_gpt_v4.ps1"
            
            # PowerShell 명령 실행
            cmd = f'powershell -NoProfile -ExecutionPolicy Bypass -File "{ps_script}" -ProcessId {self.process_id} -Message "{message}"'
            
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='utf-8')
            
            if "SUCCESS" in result.stdout:
                print(f"[✓] GPT에 메시지 전송 성공")
                return True
            else:
                print(f"[✗] 전송 실패: {result.stdout}")
                return False
                
        except Exception as e:
            print(f"[✗] 오류: {e}")
            return False
    
    def test_connection(self):
        """연결 테스트"""
        test_msg = "Claude와 연결 테스트입니다. 협업 준비 완료시 'OK'라고 응답해주세요."
        return self.send_message(test_msg)

# 테스트 실행
if __name__ == "__main__":
    gpt = GPTConnector()
    print("[GPT Connector] 연결 테스트 시작...")
    if gpt.test_connection():
        print("[✓] GPT 협업 준비 완료!")
    else:
        print("[✗] 연결 실패 - PowerShell 스크립트 확인 필요")
