"""
Windows용 Claude x ChatGPT MCP 설치 가이드
S GPT 영상 방법론 Windows 버전
"""

import os
import json
import subprocess

def setup_windows_mcp():
    """Windows MCP 설치"""
    
    print("=" * 70)
    print("Claude x ChatGPT MCP Setup for Windows")
    print("Based on S GPT's video method")
    print("=" * 70)
    
    # 1. 필요 프로그램 확인
    print("\n[1] Checking requirements...")
    
    requirements = {
        "node": "node --version",
        "npm": "npm --version",
        "python": "python --version"
    }
    
    for name, cmd in requirements.items():
        try:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                print(f"[OK] {name}: {result.stdout.strip()}")
            else:
                print(f"[X] {name} not found - please install")
        except:
            print(f"[X] {name} check failed")
    
    # 2. MCP 서버 설치
    print("\n[2] Installing MCP server...")
    
    # bun 대신 npm 사용 (Windows)
    commands = [
        "npm install -g @modelcontextprotocol/server",
        "npm install websocket base64-js"
    ]
    
    for cmd in commands:
        print(f"Running: {cmd}")
        subprocess.run(cmd, shell=True)
    
    # 3. 설정 파일 생성
    print("\n[3] Creating config files...")
    
    # Claude 설정 경로
    claude_config_path = os.path.expanduser("~\\AppData\\Roaming\\Claude\\config.json")
    
    config = {
        "mcpServers": {
            "chatgpt": {
                "command": "node",
                "args": ["mcp_server.js"],
                "env": {
                    "ENCODING": "base64",
                    "USERNAME": os.environ.get("USERNAME", "user")
                }
            }
        }
    }
    
    # 디렉토리 생성
    os.makedirs(os.path.dirname(claude_config_path), exist_ok=True)
    
    # 설정 저장
    with open(claude_config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"[OK] Config saved to: {claude_config_path}")
    
    # 4. 권한 설정 안내
    print("\n[4] Permission settings (Windows)...")
    print("    Unlike Mac, Windows doesn't need disk access permissions")
    print("    But you may need to:")
    print("    - Run as Administrator")
    print("    - Allow Windows Defender exceptions")
    print("    - Enable Developer Mode in Windows Settings")
    
    print("\n[5] Next steps:")
    print("    1. Restart Claude Desktop")
    print("    2. Open ChatGPT in browser")
    print("    3. Use Base64 encoding for Korean text")
    
    return True

if __name__ == "__main__":
    setup_windows_mcp()
