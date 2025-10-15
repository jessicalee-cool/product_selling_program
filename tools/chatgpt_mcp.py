#!/usr/bin/env python3
"""
ChatGPT MCP Server - Python Version
Simple and stable implementation with Base64 support
"""

import json
import sys
import base64
import asyncio
from typing import Any, Dict

class ChatGPTMCPServer:
    def __init__(self):
        self.name = "chatgpt"
        self.version = "1.0.0"
        
    async def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle incoming MCP requests"""
        method = request.get("method", "")
        
        if method == "initialize":
            return {
                "protocolVersion": "2024-11-05",
                "capabilities": {
                    "tools": {}
                },
                "serverInfo": {
                    "name": self.name,
                    "version": self.version
                }
            }
            
        elif method == "tools/list":
            return {
                "tools": [
                    {
                        "name": "send_to_chatgpt",
                        "description": "Send message to ChatGPT with Base64 encoding for Korean",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "message": {
                                    "type": "string",
                                    "description": "Message to send"
                                },
                                "use_base64": {
                                    "type": "boolean",
                                    "description": "Use Base64 encoding",
                                    "default": True
                                }
                            },
                            "required": ["message"]
                        }
                    }
                ]
            }
            
        elif method == "tools/call":
            tool_name = request.get("params", {}).get("name", "")
            args = request.get("params", {}).get("arguments", {})
            
            if tool_name == "send_to_chatgpt":
                return self.send_to_chatgpt(args)
                
        return {"error": f"Unknown method: {method}"}
    
    def send_to_chatgpt(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare message for ChatGPT"""
        message = args.get("message", "")
        use_base64 = args.get("use_base64", True)
        
        if use_base64:
            # Base64 인코딩
            encoded = base64.b64encode(message.encode('utf-8')).decode('ascii')
            processed = f"Base64: {encoded}"
        else:
            processed = message
            
        return {
            "content": [
                {
                    "type": "text",
                    "text": f"ChatGPT Message Ready:\n\n{processed}\n\n(Copy and paste this to ChatGPT)"
                }
            ]
        }
    
    async def run(self):
        """Run the MCP server"""
        print("ChatGPT MCP Server started", file=sys.stderr)
        
        while True:
            try:
                # Read from stdin
                line = sys.stdin.readline()
                if not line:
                    break
                    
                # Parse JSON-RPC request
                request = json.loads(line)
                
                # Handle request
                response = await self.handle_request(request)
                
                # Send response
                response["jsonrpc"] = "2.0"
                response["id"] = request.get("id")
                
                print(json.dumps(response))
                sys.stdout.flush()
                
            except Exception as e:
                error_response = {
                    "jsonrpc": "2.0",
                    "error": {
                        "code": -32603,
                        "message": str(e)
                    },
                    "id": request.get("id") if 'request' in locals() else None
                }
                print(json.dumps(error_response))
                sys.stdout.flush()

if __name__ == "__main__":
    server = ChatGPTMCPServer()
    asyncio.run(server.run())
