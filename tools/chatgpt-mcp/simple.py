#!/usr/bin/env python3
"""
ChatGPT MCP Server - Minimal stable version
"""
import json
import sys
import subprocess

def log(msg):
    sys.stderr.write(f"[ChatGPT] {msg}\n")
    sys.stderr.flush()

log("Server starting...")

while True:
    try:
        line = sys.stdin.readline()
        if not line:
            break
        
        req = json.loads(line.strip())
        method = req.get('method', '')
        
        # Create response
        resp = {'jsonrpc': '2.0', 'id': req.get('id')}
        
        if method == 'initialize':
            resp['result'] = {
                'protocolVersion': '0.1.0',
                'capabilities': {'tools': {}}
            }
        elif method == 'tools/list':
            resp['result'] = {
                'tools': [{
                    'name': 'open_chatgpt',
                    'description': 'Open ChatGPT app',
                    'inputSchema': {
                        'type': 'object',
                        'properties': {}
                    }
                }]
            }
        elif method == 'tools/call':
            if req.get('params', {}).get('name') == 'open_chatgpt':
                subprocess.Popen(['cmd', '/c', 'start', 'chatgpt:'])
                resp['result'] = {
                    'content': [{
                        'type': 'text',
                        'text': 'ChatGPT opened'
                    }]
                }
        elif 'notification' in method:
            continue  # Skip notifications
        else:
            resp['result'] = {}
        
        sys.stdout.write(json.dumps(resp) + '\n')
        sys.stdout.flush()
        
    except Exception as e:
        log(f"Error: {e}")
        continue
