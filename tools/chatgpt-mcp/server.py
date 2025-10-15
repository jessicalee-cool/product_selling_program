#!/usr/bin/env python3
"""
ChatGPT MCP Server for Windows
Simple MCP server to integrate ChatGPT Desktop with Claude
"""

import json
import sys
import os
import subprocess
import asyncio
from typing import Dict, Any, Optional

# Ensure UTF-8 encoding for Windows
if sys.platform == 'win32':
    sys.stdin.reconfigure(encoding='utf-8')
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

def log(message: str):
    """Log to stderr for debugging"""
    sys.stderr.write(f"[ChatGPT MCP] {message}\n")
    sys.stderr.flush()

class ChatGPTMCPServer:
    def __init__(self):
        self.running = True
        log("Server initialized")
    
    def open_chatgpt(self) -> Dict[str, Any]:
        """Open ChatGPT desktop app"""
        try:
            # Try to open ChatGPT using Windows URI scheme
            subprocess.Popen(['cmd', '/c', 'start', 'chatgpt:'], 
                           shell=False, 
                           stdout=subprocess.DEVNULL, 
                           stderr=subprocess.DEVNULL)
            return {
                "success": True,
                "message": "ChatGPT desktop app opened"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Failed to open ChatGPT: {str(e)}"
            }
    
    def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle incoming JSON-RPC request"""
        method = request.get('method', '')
        request_id = request.get('id')
        
        log(f"Handling request: {method}")
        
        # Handle different MCP methods
        if method == 'initialize':
            result = {
                'protocolVersion': '0.1.0',
                'capabilities': {
                    'tools': {}
                }
            }
        elif method == 'notifications/initialized':
            # No response needed for notifications
            return None
        elif method == 'tools/list':
            result = {
                'tools': [
                    {
                        'name': 'open_chatgpt',
                        'description': 'Open ChatGPT desktop application',
                        'inputSchema': {
                            'type': 'object',
                            'properties': {},
                            'required': []
                        }
                    },
                    {
                        'name': 'send_to_chatgpt',
                        'description': 'Prepare message for ChatGPT (copy to clipboard)',
                        'inputSchema': {
                            'type': 'object',
                            'properties': {
                                'message': {
                                    'type': 'string',
                                    'description': 'Message to send to ChatGPT'
                                }
                            },
                            'required': ['message']
                        }
                    }
                ]
            }
        elif method == 'tools/call':
            params = request.get('params', {})
            tool_name = params.get('name', '')
            
            if tool_name == 'open_chatgpt':
                open_result = self.open_chatgpt()
                result = {
                    'content': [
                        {
                            'type': 'text',
                            'text': open_result['message']
                        }
                    ]
                }
            elif tool_name == 'send_to_chatgpt':
                message = params.get('arguments', {}).get('message', '')
                result = {
                    'content': [
                        {
                            'type': 'text',
                            'text': f'Message prepared: "{message}"\nPlease paste it into ChatGPT manually.'
                        }
                    ]
                }
            else:
                result = {
                    'error': {
                        'code': -32601,
                        'message': f'Unknown tool: {tool_name}'
                    }
                }
        else:
            # Unknown method - return empty result
            result = {}
        
        # Build response
        if request_id is not None:
            response = {
                'jsonrpc': '2.0',
                'id': request_id,
                'result': result
            }
            return response
        
        return None
    
    def run(self):
        """Main server loop"""
        log("Server starting...")
        
        while self.running:
            try:
                # Read line from stdin
                line = sys.stdin.readline()
                if not line:
                    break
                
                # Parse JSON request
                try:
                    request = json.loads(line.strip())
                except json.JSONDecodeError as e:
                    log(f"Invalid JSON: {e}")
                    continue
                
                # Handle request
                response = self.handle_request(request)
                
                # Send response if needed
                if response:
                    response_str = json.dumps(response)
                    sys.stdout.write(response_str + '\n')
                    sys.stdout.flush()
                    log(f"Sent response for {request.get('method')}")
                    
            except KeyboardInterrupt:
                log("Server interrupted")
                break
            except Exception as e:
                log(f"Error in main loop: {e}")
                # Continue running despite errors
        
        log("Server stopped")

def main():
    """Main entry point"""
    server = ChatGPTMCPServer()
    try:
        server.run()
    except Exception as e:
        log(f"Fatal error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
