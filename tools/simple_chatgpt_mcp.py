#!/usr/bin/env python3
"""
Ultra Simple ChatGPT MCP Server
Minimal implementation that just works
"""

import sys
import json
import base64

def log(message):
    """Log to stderr"""
    print(message, file=sys.stderr)

def send_response(response):
    """Send JSON-RPC response"""
    print(json.dumps(response))
    sys.stdout.flush()

def main():
    log("ChatGPT MCP Server Starting...")
    
    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break
            
            request = json.loads(line.strip())
            method = request.get("method", "")
            request_id = request.get("id")
            
            # Initialize
            if method == "initialize":
                response = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {
                            "tools": {}
                        },
                        "serverInfo": {
                            "name": "chatgpt",
                            "version": "1.0.0"
                        }
                    }
                }
                send_response(response)
            
            # List tools
            elif method == "tools/list":
                response = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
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
                            }
                        ]
                    }
                }
                send_response(response)
            
            # Call tool
            elif method == "tools/call":
                params = request.get("params", {})
                tool_name = params.get("name", "")
                args = params.get("arguments", {})
                
                if tool_name == "send_to_chatgpt":
                    message = args.get("message", "")
                    
                    # Base64 encode if Korean
                    if any(ord(c) > 127 for c in message):
                        encoded = base64.b64encode(message.encode('utf-8')).decode('ascii')
                        output = f"Base64: {encoded}"
                    else:
                        output = message
                    
                    response = {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "result": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": f"Send to ChatGPT:\n{output}"
                                }
                            ]
                        }
                    }
                    send_response(response)
                else:
                    # Unknown tool
                    response = {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "error": {
                            "code": -32601,
                            "message": f"Unknown tool: {tool_name}"
                        }
                    }
                    send_response(response)
            
            # Unknown method
            else:
                response = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {
                        "code": -32601,
                        "message": f"Method not found: {method}"
                    }
                }
                send_response(response)
                
        except json.JSONDecodeError as e:
            log(f"JSON decode error: {e}")
        except Exception as e:
            log(f"Error: {e}")
            # Send error response
            if 'request_id' in locals():
                response = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {
                        "code": -32603,
                        "message": str(e)
                    }
                }
                send_response(response)

if __name__ == "__main__":
    main()
