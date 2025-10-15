#!/usr/bin/env python3
"""
ChatGPT Browser MCP - Auto Driver Version
"""
import sys
import json
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os

# 로그 파일 경로
LOG_FILE = r"D:\구매대행분석\tools\chatgpt-mcp\mcp.log"

def log(message):
    """로그 기록"""
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} - {message}\n")

class ChatGPTBrowser:
    def __init__(self):
        self.driver = None
        
    def start(self):
        if not self.driver:
            try:
                log("Starting Chrome...")
                options = webdriver.ChromeOptions()
                options.add_argument(r"user-data-dir=C:\Users\agrip\AppData\Local\Google\Chrome\User Data")
                options.add_argument("profile-directory=Default")
                options.add_experimental_option('excludeSwitches', ['enable-logging'])
                
                # Auto download and setup Chrome driver
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=options)
                
                log("Opening ChatGPT...")
                self.driver.get("https://chat.openai.com")
                time.sleep(3)
                log("ChatGPT opened")
                return True
            except Exception as e:
                log(f"Error starting browser: {e}")
                return False
    
    def send_and_get(self, message):
        try:
            if not self.start():
                return "Failed to start browser"
            
            log(f"Sending message: {message}")
            
            # Find input
            textarea = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "textarea"))
            )
            
            # Send message
            textarea.clear()
            textarea.send_keys(message)
            textarea.send_keys(Keys.RETURN)
            
            log("Message sent, waiting for response...")
            
            # Wait for response
            time.sleep(8)
            
            # Get last assistant message
            messages = self.driver.find_elements(By.CSS_SELECTOR, "[data-message-author-role='assistant']")
            if messages:
                response = messages[-1].text
                log(f"Response received: {response[:100]}...")
                return response
            
            log("No response found")
            return "No response found"
            
        except Exception as e:
            log(f"Error in send_and_get: {e}")
            return f"Error: {str(e)}"

# Global browser instance
browser = None

def main():
    global browser
    browser = ChatGPTBrowser()
    
    log("MCP Server started")
    
    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break
            
            log(f"Request: {line.strip()}")
            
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
                            "description": "Send message to ChatGPT via browser",
                            "inputSchema": {
                                "type": "object",
                                "properties": {
                                    "message": {
                                        "type": "string",
                                        "description": "Message to send to ChatGPT"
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
            
            response_json = json.dumps(response)
            log(f"Response: {response_json[:200]}...")
            
            print(response_json, flush=True)
            
        except json.JSONDecodeError as e:
            log(f"JSON decode error: {e}")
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
            log(f"Error: {e}")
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
    # Clear log file at start
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(f"=== MCP Server Started at {time.strftime('%Y-%m-%d %H:%M:%S')} ===\n")
    
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        # Test mode
        print("Testing browser automation...")
        browser = ChatGPTBrowser()
        response = browser.send_and_get("What is 5+5?")
        print(f"Response: {response}")
    else:
        # MCP server mode
        main()
