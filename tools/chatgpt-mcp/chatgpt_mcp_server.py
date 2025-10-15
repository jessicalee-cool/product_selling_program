#!/usr/bin/env python3
"""
ChatGPT MCP Server - 양방향 통신 (간단한 버전)
PowerShell 브릿지를 통한 데스크톱 앱 제어
"""

import sys
import json
import subprocess
import logging

# 로깅 설정
logging.basicConfig(
    level=logging.DEBUG, 
    filename='D:\\구매대행분석\\tools\\chatgpt-mcp\\chatgpt_mcp.log',
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class ChatGPTMCPServer:
    def __init__(self):
        self.ps_script = r"D:\구매대행분석\tools\chatgpt-mcp\chatgpt_bridge.ps1"
        
    def call_powershell(self, message="", mode="send_receive"):
        """PowerShell 스크립트 호출"""
        try:
            command = [
                "powershell.exe",
                "-NoProfile",
                "-ExecutionPolicy", "Bypass",
                "-File", self.ps_script,
                "-Message", message,
                "-Mode", mode
            ]
            
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                encoding='utf-8',
                timeout=60
            )
            
            if result.stdout:
                try:
                    return json.loads(result.stdout)
                except:
                    return {"status": "SUCCESS", "response": result.stdout}
            else:
                return {"status": "ERROR", "message": result.stderr or "No output"}
                
        except Exception as e:
            logging.error(f"PowerShell error: {e}")
            return {"status": "ERROR", "message": str(e)}
    
    def process_request(self, request):
        """요청 처리"""
        try:
            method = request.get("method")
            params = request.get("params", {})
            
            if method == "initialize":
                return {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {
                        "tools": {}
                    },
                    "serverInfo": {
                        "name": "chatgpt",
                        "version": "1.0.0"
                    }
                }
            
            elif method == "tools/list":
                return {
                    "tools": [
                        {
                            "name": "send_to_chatgpt",
                            "description": "Send message to ChatGPT",
                            "inputSchema": {
                                "type": "object",
                                "properties": {
                                    "message": {
                                        "type": "string",
                                        "description": "Message to send"
                                    }
                                },
                                "required": ["message"]
                            }
                        },
                        {
                            "name": "chat_with_gpt",
                            "description": "Chat with ChatGPT and get response",
                            "inputSchema": {
                                "type": "object",
                                "properties": {
                                    "message": {
                                        "type": "string",
                                        "description": "Message to send"
                                    }
                                },
                                "required": ["message"]
                            }
                        }
                    ]
                }
            
            elif method == "tools/call":
                tool_name = params.get("name")
                arguments = params.get("arguments", {})
                
                if tool_name == "send_to_chatgpt":
                    message = arguments.get("message", "")
                    result = self.call_powershell(message, "send_only")
                    
                    return {
                        "content": [
                            {
                                "type": "text",
                                "text": "Message sent" if result.get("status") == "SUCCESS" else f"Failed: {result.get('message', 'Unknown error')}"
                            }
                        ]
                    }
                
                elif tool_name == "chat_with_gpt":
                    message = arguments.get("message", "")
                    result = self.call_powershell(message, "send_receive")
                    
                    if result.get("status") == "SUCCESS":
                        response_text = result.get("response", "No response received")
                    else:
                        response_text = f"Error: {result.get('message', 'Failed to get response')}"
                    
                    return {
                        "content": [
                            {
                                "type": "text",
                                "text": response_text
                            }
                        ]
                    }
                
                else:
                    return {
                        "error": {
                            "code": -32601,
                            "message": f"Unknown tool: {tool_name}"
                        }
                    }
            
            else:
                return {
                    "error": {
                        "code": -32601,
                        "message": f"Unknown method: {method}"
                    }
                }
                
        except Exception as e:
            logging.error(f"Process request error: {e}")
            return {
                "error": {
                    "code": -32603,
                    "message": str(e)
                }
            }
    
    def run(self):
        """메인 루프"""
        logging.info("ChatGPT MCP Server started")
        print("ChatGPT MCP Server ready", file=sys.stderr)
        
        while True:
            try:
                line = sys.stdin.readline()
                if not line:
                    break
                
                # 요청 파싱
                request = json.loads(line.strip())
                logging.debug(f"Request: {request}")
                
                # 처리
                result = self.process_request(request)
                
                # 응답
                response = {
                    "jsonrpc": "2.0",
                    "id": request.get("id")
                }
                
                if "error" in result:
                    response["error"] = result["error"]
                else:
                    response["result"] = result
                
                # 전송
                print(json.dumps(response))
                sys.stdout.flush()
                logging.debug(f"Response: {response}")
                
            except json.JSONDecodeError as e:
                logging.error(f"JSON error: {e}")
                error_response = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {
                        "code": -32700,
                        "message": "Parse error"
                    }
                }
                print(json.dumps(error_response))
                sys.stdout.flush()
                
            except Exception as e:
                logging.error(f"Unexpected error: {e}")

if __name__ == "__main__":
    try:
        server = ChatGPTMCPServer()
        server.run()
    except Exception as e:
        logging.error(f"Server failed: {e}")
        print(f"Server error: {e}", file=sys.stderr)
