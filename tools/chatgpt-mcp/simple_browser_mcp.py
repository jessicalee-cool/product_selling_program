#!/usr/bin/env python3
"""
ChatGPT Browser MCP - Fixed Simple Version
"""
import sys
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

class ChatGPTBrowser:
    def __init__(self):
        options = webdriver.ChromeOptions()
        options.add_argument(r"user-data-dir=C:\Users\agrip\AppData\Local\Google\Chrome\User Data")
        options.add_argument("profile-directory=Default")
        options.add_experimental_option('excludeSwitches', ['enable-logging'])
        self.driver = None
        self.options = options
        
    def start(self):
        if not self.driver:
            self.driver = webdriver.Chrome(options=self.options)
            self.driver.get("https://chat.openai.com")
            time.sleep(3)
    
    def send_and_get(self, message):
        try:
            self.start()
            
            # Find input
            textarea = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "textarea"))
            )
            
            # Send message
            textarea.clear()
            textarea.send_keys(message)
            textarea.send_keys(Keys.RETURN)
            
            # Wait for response
            time.sleep(5)
            
            # Get last assistant message
            messages = self.driver.find_elements(By.CSS_SELECTOR, "[data-message-author-role='assistant']")
            if messages:
                return messages[-1].text
            
            return "No response found"
            
        except Exception as e:
            return f"Error: {str(e)}"

# Global browser instance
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
            
            # Process request
            if method == "initialize":
                result = {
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
                result = {
                    "tools": [
                        {
                            "name": "chat_with_gpt",
                            "description": "Send message to ChatGPT",
                            "inputSchema": {
                                "type": "object",
                                "properties": {
                                    "message": {
                                        "type": "string"
                                    }
                                },
                                "required": ["message"]
                            }
                        }
                    ]
                }
            
            elif method == "tools/call":
                params = request.get("params", {})
                tool_name = params.get("name")
                
                if tool_name == "chat_with_gpt":
                    args = params.get("arguments", {})
                    message = args.get("message", "Hello")
                    
                    response_text = browser.send_and_get(message)
                    
                    result = {
                        "content": [
                            {
                                "type": "text",
                                "text": response_text
                            }
                        ]
                    }
                else:
                    result = {
                        "content": [
                            {
                                "type": "text",
                                "text": "Unknown tool"
                            }
                        ]
                    }
            
            else:
                result = {
                    "content": [
                        {
                            "type": "text",
                            "text": f"Unknown method: {method}"
                        }
                    ]
                }
            
            # Send response
            response = {
                "jsonrpc": "2.0",
                "id": id_val,
                "result": result
            }
            
            print(json.dumps(response), flush=True)
            
        except json.JSONDecodeError:
            error_response = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {
                    "code": -32700,
                    "message": "Parse error"
                }
            }
            print(json.dumps(error_response), flush=True)
            
        except Exception as e:
            error_response = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {
                    "code": -32603,
                    "message": str(e)
                }
            }
            print(json.dumps(error_response), flush=True)

if __name__ == "__main__":
    main()
