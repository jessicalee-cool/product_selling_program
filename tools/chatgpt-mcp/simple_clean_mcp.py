#!/usr/bin/env python3
"""
ChatGPT Browser MCP - Simple Clean Version
"""
import sys
import json
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

class ChatGPTBrowser:
    def __init__(self):
        self.driver = None
        
    def start(self):
        if not self.driver:
            try:
                # Simple Chrome without profile
                options = webdriver.ChromeOptions()
                options.add_argument('--disable-gpu')
                options.add_argument('--no-sandbox')
                options.add_experimental_option('excludeSwitches', ['enable-logging'])
                
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=options)
                
                self.driver.get("https://chat.openai.com")
                time.sleep(3)
                
                print("Browser opened. Please login manually if needed.", file=sys.stderr)
                return True
            except Exception as e:
                print(f"Error: {e}", file=sys.stderr)
                return False
    
    def send_and_get(self, message):
        try:
            if not self.start():
                return "Failed to start browser"
            
            # Find textarea
            textareas = self.driver.find_elements(By.CSS_SELECTOR, "textarea")
            if not textareas:
                return "Not logged in. Please login manually in the browser."
            
            textarea = textareas[0]
            textarea.clear()
            textarea.send_keys(message)
            textarea.send_keys(Keys.RETURN)
            
            # Wait for response
            time.sleep(8)
            
            # Get response
            messages = self.driver.find_elements(By.CSS_SELECTOR, "[data-message-author-role='assistant']")
            if messages:
                return messages[-1].text
            
            return "No response found"
            
        except Exception as e:
            return f"Error: {str(e)}"

browser = None

def main():
    global browser
    browser = ChatGPTBrowser()
    
    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break
            
            request = json.loads(line.strip())
            method = request.get("method")
            id_val = request.get("id")
            
            if method.startswith("notifications/"):
                continue
            
            if method == "initialize":
                result = {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "chatgpt", "version": "1.0"}
                }
            
            elif method == "tools/list":
                result = {
                    "tools": [{
                        "name": "chat_with_gpt",
                        "description": "Chat with ChatGPT",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "message": {"type": "string"}
                            },
                            "required": ["message"]
                        }
                    }]
                }
            
            elif method in ["resources/list", "prompts/list"]:
                result = {method.split("/")[0]: []}
            
            elif method == "tools/call":
                params = request.get("params", {})
                if params.get("name") == "chat_with_gpt":
                    message = params.get("arguments", {}).get("message", "")
                    response = browser.send_and_get(message)
                    result = {
                        "content": [{"type": "text", "text": response}]
                    }
                else:
                    result = {"error": {"code": -32601, "message": "Unknown tool"}}
            
            else:
                result = {"error": {"code": -32601, "message": f"Unknown method: {method}"}}
            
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
                "error": {"code": -32603, "message": str(e)}
            }), flush=True)

if __name__ == "__main__":
    main()
