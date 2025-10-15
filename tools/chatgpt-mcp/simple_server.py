#!/usr/bin/env python3
"""
ChatGPT MCP Server - Simplest Working Version
"""
import sys
import json
import subprocess
import time

class ChatGPTServer:
    def __init__(self):
        self.powershell_script = r"D:\구매대행분석\tools\chatgpt-mcp\send_message.ps1"
        
    def send_to_chatgpt(self, message):
        """PowerShell을 통해 메시지 전송"""
        try:
            cmd = [
                "powershell.exe",
                "-NoProfile",
                "-ExecutionPolicy", "Bypass",
                "-Command",
                f"& '{self.powershell_script}' -Message '{message}'"
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            return "Message sent to ChatGPT"
        except Exception as e:
            return f"Error: {str(e)}"
    
    def handle_request(self, request):
        method = request.get("method")
        
        if method == "initialize":
            return {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "chatgpt", "version": "1.0.0"}
            }
        
        elif method == "tools/list":
            return {
                "tools": [{
                    "name": "send_to_chatgpt",
                    "description": "Send message to ChatGPT",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "message": {"type": "string"}
                        },
                        "required": ["message"]
                    }
                }]
            }
        
        elif method == "tools/call":
            params = request.get("params", {})
            if params.get("name") == "send_to_chatgpt":
                message = params.get("arguments", {}).get("message", "")
                result = self.send_to_chatgpt(message)
                return {
                    "content": [{
                        "type": "text",
                        "text": result
                    }]
                }
        
        return {"error": {"code": -32601, "message": "Unknown method"}}
    
    def run(self):
        while True:
            try:
                line = sys.stdin.readline()
                if not line:
                    break
                
                request = json.loads(line.strip())
                result = self.handle_request(request)
                
                response = {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "result": result
                }
                
                print(json.dumps(response))
                sys.stdout.flush()
                
            except Exception as e:
                error_response = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32603, "message": str(e)}
                }
                print(json.dumps(error_response))
                sys.stdout.flush()

if __name__ == "__main__":
    server = ChatGPTServer()
    server.run()
