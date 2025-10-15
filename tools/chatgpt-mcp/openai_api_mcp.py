#!/usr/bin/env python3
"""
OpenAI API MCP Server - 100% Working Solution
API 키만 있으면 완벽하게 작동
"""
import sys
import json
import os
from openai import OpenAI

# API 키 설정 (환경 변수 또는 직접 입력)
API_KEY = os.getenv("OPENAI_API_KEY", "sk-YOUR_API_KEY_HERE")

class ChatGPTAPI:
    def __init__(self, api_key=None):
        self.client = OpenAI(api_key=api_key or API_KEY)
        
    def chat(self, message, model="gpt-4o-mini"):
        """ChatGPT API 호출"""
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": message}
                ],
                temperature=0.7,
                max_tokens=2000
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"API Error: {str(e)}"

def main():
    """MCP 서버 메인 루프"""
    chatgpt = ChatGPTAPI()
    
    print("OpenAI API MCP Server ready", file=sys.stderr)
    
    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break
            
            request = json.loads(line.strip())
            method = request.get("method")
            id_val = request.get("id")
            
            # 알림은 무시
            if method and method.startswith("notifications/"):
                continue
            
            if method == "initialize":
                result = {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {
                        "name": "chatgpt-api",
                        "version": "1.0.0"
                    }
                }
            
            elif method == "tools/list":
                result = {
                    "tools": [{
                        "name": "chat_with_gpt",
                        "description": "Chat with ChatGPT using OpenAI API",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "message": {
                                    "type": "string",
                                    "description": "Message to send"
                                },
                                "model": {
                                    "type": "string",
                                    "description": "Model to use (gpt-4o-mini, gpt-4o, gpt-3.5-turbo)",
                                    "default": "gpt-4o-mini"
                                }
                            },
                            "required": ["message"]
                        }
                    }]
                }
            
            elif method == "resources/list":
                result = {"resources": []}
            
            elif method == "prompts/list":
                result = {"prompts": []}
            
            elif method == "tools/call":
                params = request.get("params", {})
                tool_name = params.get("name")
                
                if tool_name == "chat_with_gpt":
                    args = params.get("arguments", {})
                    message = args.get("message", "")
                    model = args.get("model", "gpt-4o-mini")
                    
                    response = chatgpt.chat(message, model)
                    
                    result = {
                        "content": [{
                            "type": "text",
                            "text": response
                        }]
                    }
                else:
                    result = {
                        "error": {
                            "code": -32601,
                            "message": f"Unknown tool: {tool_name}"
                        }
                    }
            
            else:
                result = {
                    "error": {
                        "code": -32601,
                        "message": f"Unknown method: {method}"
                    }
                }
            
            # 응답 전송
            response = {"jsonrpc": "2.0", "id": id_val}
            if "error" in result:
                response["error"] = result["error"]
            else:
                response["result"] = result
            
            print(json.dumps(response), flush=True)
            
        except Exception as e:
            print(json.dumps({
                "jsonrpc": "2.0",
                "id": None,
                "error": {
                    "code": -32603,
                    "message": str(e)
                }
            }), flush=True)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        # 테스트 모드
        print("Testing OpenAI API...")
        chatgpt = ChatGPTAPI()
        response = chatgpt.chat("What is 5+5?")
        print(f"Response: {response}")
    else:
        # MCP 서버 모드
        main()
