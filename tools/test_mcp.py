"""
Test ChatGPT MCP Server
"""

import json
import subprocess
import base64

def test_mcp_server():
    """MCP 서버 테스트"""
    
    print("Testing ChatGPT MCP Server...")
    
    # 테스트 요청들
    test_requests = [
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {}
        },
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list",
            "params": {}
        },
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "send_to_chatgpt",
                "arguments": {
                    "message": "안녕하세요 ChatGPT",
                    "use_base64": True
                }
            }
        }
    ]
    
    # 서버 실행
    process = subprocess.Popen(
        ["python", "-u", "D:\\구매대행분석\\tools\\chatgpt_mcp.py"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding='utf-8'
    )
    
    try:
        for request in test_requests:
            # 요청 전송
            request_str = json.dumps(request)
            print(f"\n→ Request: {request_str}")
            
            process.stdin.write(request_str + "\n")
            process.stdin.flush()
            
            # 응답 받기
            response_line = process.stdout.readline()
            if response_line:
                response = json.loads(response_line)
                print(f"← Response: {json.dumps(response, indent=2, ensure_ascii=False)}")
                
                # Base64 디코딩 테스트
                if request["id"] == 3:
                    content = response.get("content", [{}])[0].get("text", "")
                    if "Base64:" in content:
                        encoded_part = content.split("Base64: ")[1].split("\n")[0]
                        decoded = base64.b64decode(encoded_part).decode('utf-8')
                        print(f"  Decoded: {decoded}")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        process.terminate()

if __name__ == "__main__":
    test_mcp_server()
