#!/usr/bin/env python3
"""
ChatGPT MCP Server - Click-based Automation
완전 자동화, 실시간, 토큰 절약, 빠른 속도
"""
import time
import json
import sys
import os

try:
    import pyautogui
    import pyperclip
except ImportError:
    print("Installing required packages...", file=sys.stderr)
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyautogui", "pyperclip"])
    import pyautogui
    import pyperclip

class ChatGPTAutomation:
    def __init__(self):
        self.position_file = os.path.join(os.path.dirname(__file__), 'chatgpt_position.json')
        self.input_position = None
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.1
        self.load_position()
    
    def load_position(self):
        """저장된 위치 로드"""
        try:
            with open(self.position_file, 'r') as f:
                data = json.load(f)
                self.input_position = (data['x'], data['y'])
                return True
        except:
            return False
    
    def save_position(self, x, y):
        """위치 저장"""
        with open(self.position_file, 'w') as f:
            json.dump({'x': x, 'y': y}, f)
    
    def setup(self):
        """초기 설정"""
        print("ChatGPT Setup", file=sys.stderr)
        print("1. Open ChatGPT window", file=sys.stderr)
        print("2. Position mouse over input box in 5 seconds", file=sys.stderr)
        
        for i in range(5, 0, -1):
            print(f"{i}...", file=sys.stderr)
            time.sleep(1)
        
        x, y = pyautogui.position()
        self.save_position(x, y)
        self.input_position = (x, y)
        print(f"Position saved: ({x}, {y})", file=sys.stderr)
        return True
    
    def send_message(self, message):
        """메시지 전송"""
        if not self.input_position:
            return False
        
        # Click input box
        pyautogui.click(self.input_position[0], self.input_position[1])
        time.sleep(0.3)
        
        # Clear existing text
        pyautogui.hotkey('ctrl', 'a')
        time.sleep(0.1)
        pyautogui.press('delete')
        time.sleep(0.1)
        
        # Type message
        pyperclip.copy(message)
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(0.2)
        
        # Send
        pyautogui.press('enter')
        time.sleep(0.5)
        
        return True
    
    def get_response(self, wait_time=8):
        """응답 받기"""
        # Wait for response
        time.sleep(wait_time)
        
        # Select all and copy
        pyautogui.hotkey('ctrl', 'a')
        time.sleep(0.3)
        pyautogui.hotkey('ctrl', 'c')
        time.sleep(0.3)
        
        text = pyperclip.paste()
        return text
    
    def chat(self, message):
        """대화"""
        if not self.input_position:
            if not self.setup():
                return "ERROR: Setup required"
        
        if not self.send_message(message):
            return "ERROR: Failed to send"
        
        full_text = self.get_response()
        
        # Parse response
        if message in full_text:
            parts = full_text.split(message)
            if len(parts) > 1:
                response = parts[-1].strip()
                # Clean up
                lines = [l.strip() for l in response.split('\n') 
                        if l.strip() and not any(x in l for x in ['Copy', 'Share', 'Regenerate'])]
                return ' '.join(lines) if lines else response
        
        return full_text

def handle_request(automation, request):
    """Handle MCP request"""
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
                    "name": "chat_with_gpt",
                    "description": "Chat with ChatGPT",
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
        tool = params.get("name")
        args = params.get("arguments", {})
        
        if tool == "chat_with_gpt":
            message = args.get("message", "")
            response = automation.chat(message)
            return {
                "content": [
                    {
                        "type": "text",
                        "text": response
                    }
                ]
            }
    
    return {"error": {"code": -32601, "message": f"Unknown method: {method}"}}

def main():
    """Main MCP server loop"""
    automation = ChatGPTAutomation()
    
    # Setup mode
    if len(sys.argv) > 1:
        if sys.argv[1] == "setup":
            automation.setup()
            return
        elif sys.argv[1] == "test":
            response = automation.chat("Hello! Reply with OK if you hear me.")
            print(f"Response: {response}")
            return
    
    # MCP server mode
    print("ChatGPT MCP Server ready", file=sys.stderr)
    
    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break
            
            request = json.loads(line.strip())
            result = handle_request(automation, request)
            
            response = {
                "jsonrpc": "2.0",
                "id": request.get("id")
            }
            
            if "error" in result:
                response["error"] = result["error"]
            else:
                response["result"] = result
            
            print(json.dumps(response))
            sys.stdout.flush()
            
        except json.JSONDecodeError:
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
            error_response = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {
                    "code": -32603,
                    "message": str(e)
                }
            }
            print(json.dumps(error_response))
            sys.stdout.flush()

if __name__ == "__main__":
    main()
