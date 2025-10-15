"""
Windows용 MCP 디버깅 가이드
Claude x ChatGPT 통합 디버깅
"""

import os
import json
import subprocess
import logging
from datetime import datetime

class MCPDebugger:
    """MCP 디버깅 도구"""
    
    def __init__(self):
        # Windows 로그 경로
        self.log_path = os.path.expanduser("~\\AppData\\Local\\Claude\\Logs")
        os.makedirs(self.log_path, exist_ok=True)
        
        # 로거 설정
        self.setup_logging()
        
    def setup_logging(self):
        """로깅 설정"""
        log_file = os.path.join(self.log_path, f"mcp_debug_{datetime.now().strftime('%Y%m%d')}.log")
        
        logging.basicConfig(
            level=logging.DEBUG,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def check_server_status(self):
        """서버 상태 확인"""
        self.logger.info("Checking MCP server status...")
        
        # 프로세스 확인
        try:
            result = subprocess.run(
                "tasklist | findstr node",
                shell=True,
                capture_output=True,
                text=True
            )
            
            if "node.exe" in result.stdout:
                self.logger.info("✓ Node.js servers running")
                return True
            else:
                self.logger.warning("✗ No Node.js servers found")
                return False
                
        except Exception as e:
            self.logger.error(f"Error checking status: {e}")
            return False
    
    def view_logs(self):
        """로그 보기"""
        self.logger.info("Viewing MCP logs...")
        
        # Windows용 tail 대체
        log_files = [
            os.path.join(self.log_path, f)
            for f in os.listdir(self.log_path)
            if f.startswith("mcp") and f.endswith(".log")
        ]
        
        for log_file in log_files:
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    last_20 = lines[-20:] if len(lines) > 20 else lines
                    
                    self.logger.info(f"\n=== {os.path.basename(log_file)} ===")
                    for line in last_20:
                        print(line.strip())
                        
            except Exception as e:
                self.logger.error(f"Error reading {log_file}: {e}")
    
    def enable_devtools(self):
        """개발자 도구 활성화"""
        self.logger.info("Enabling developer tools...")
        
        # Windows 경로
        dev_settings_path = os.path.expanduser(
            "~\\AppData\\Local\\Claude\\developer_settings.json"
        )
        
        dev_settings = {"allowDevTools": True}
        
        try:
            with open(dev_settings_path, 'w') as f:
                json.dump(dev_settings, f, indent=2)
            
            self.logger.info(f"✓ DevTools enabled at {dev_settings_path}")
            self.logger.info("  Use Ctrl+Shift+I to open DevTools")
            return True
            
        except Exception as e:
            self.logger.error(f"Error enabling DevTools: {e}")
            return False
    
    def check_working_directory(self):
        """작업 디렉토리 확인"""
        self.logger.info("Checking working directories...")
        
        config_path = os.path.expanduser(
            "~\\AppData\\Roaming\\Claude\\claude_desktop_config.json"
        )
        
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            
            self.logger.info("\n=== MCP Server Paths ===")
            for server_name, server_config in config.get("mcpServers", {}).items():
                command = server_config.get("command", "")
                args = server_config.get("args", [])
                
                self.logger.info(f"\n{server_name}:")
                self.logger.info(f"  Command: {command}")
                
                # 절대 경로 확인
                for arg in args:
                    if os.path.exists(arg):
                        if os.path.isabs(arg):
                            self.logger.info(f"  ✓ Absolute path: {arg}")
                        else:
                            self.logger.warning(f"  ✗ Relative path: {arg}")
                            
        except Exception as e:
            self.logger.error(f"Error checking config: {e}")
    
    def check_environment(self):
        """환경 변수 확인"""
        self.logger.info("Checking environment variables...")
        
        important_vars = [
            "PATH",
            "HOME",
            "USERPROFILE",
            "APPDATA",
            "LOCALAPPDATA",
            "NODE_PATH",
            "PYTHONPATH"
        ]
        
        self.logger.info("\n=== Environment Variables ===")
        for var in important_vars:
            value = os.environ.get(var, "NOT SET")
            if value != "NOT SET":
                self.logger.info(f"  {var}: {value[:100]}...")
            else:
                self.logger.warning(f"  {var}: NOT SET")
    
    def test_base64_bridge(self):
        """Base64 브릿지 테스트"""
        self.logger.info("\n=== Testing Base64 Bridge ===")
        
        import base64
        
        test_messages = [
            "안녕하세요 ChatGPT",
            "오징어 게임 레고 스타일",
            "아디다스 무드보드"
        ]
        
        for msg in test_messages:
            encoded = base64.b64encode(msg.encode('utf-8')).decode('ascii')
            self.logger.info(f"\nOriginal: {msg}")
            self.logger.info(f"Encoded: Base64: {encoded[:50]}...")
            
            # 디코딩 테스트
            try:
                decoded = base64.b64decode(encoded).decode('utf-8')
                if decoded == msg:
                    self.logger.info("✓ Encoding/Decoding successful")
                else:
                    self.logger.error("✗ Decoding mismatch")
            except Exception as e:
                self.logger.error(f"✗ Decoding error: {e}")
    
    def run_diagnostics(self):
        """전체 진단 실행"""
        self.logger.info("=" * 60)
        self.logger.info("MCP DIAGNOSTICS FOR CLAUDE x CHATGPT")
        self.logger.info("=" * 60)
        
        # 1. 서버 상태
        self.check_server_status()
        
        # 2. 작업 디렉토리
        self.check_working_directory()
        
        # 3. 환경 변수
        self.check_environment()
        
        # 4. Base64 테스트
        self.test_base64_bridge()
        
        # 5. 로그 확인
        self.view_logs()
        
        # 6. DevTools 활성화
        self.enable_devtools()
        
        self.logger.info("\n" + "=" * 60)
        self.logger.info("DIAGNOSTICS COMPLETE")
        self.logger.info("=" * 60)

def main():
    debugger = MCPDebugger()
    debugger.run_diagnostics()

if __name__ == "__main__":
    main()
