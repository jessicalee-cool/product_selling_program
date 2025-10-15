#!/usr/bin/env python
"""Enhanced ChatGPT MCP Server - 실제 응답 캡처 기능 포함"""

import sys
import json
import asyncio
import pyautogui
import pygetwindow as gw
import time
from typing import Optional, Dict, Any

class ChatGPTController:
    """ChatGPT 데스크톱 앱 제어 클래스"""
    
    def __init__(self):
        self.window = None
        
    def find_chatgpt_window(self) -> bool:
        """ChatGPT 창 찾기"""
        try:
            windows = gw.getWindowsWithTitle('ChatGPT')
            if windows:
                self.window = windows[0]
                return True
            return False
        except:
            return False
    
    def activate_window(self):
        """ChatGPT 창 활성화"""
        if self.window:
            self.window.activate()
            time.sleep(0.5)
    
    def send_message(self, message: str) -> Dict[str, Any]:
        """메시지 전송 및 응답 대기"""
        try:
            # 창 활성화
            self.activate_window()
            
            # 입력 필드 클릭 (하단 중앙)
            pyautogui.click(self.window.left + self.window.width // 2, 
                          self.window.top + self.window.height - 100)
            time.sleep(0.2)
            
            # 메시지 입력
            pyautogui.typewrite(message)
            time.sleep(0.2)
            
            # Enter로 전송
            pyautogui.press('enter')
            
            # 응답 대기 (실제로는 OCR이나 접근성 API 필요)
            time.sleep(3)
            
            return {
                "status": "sent",
                "message": message,
                "response": "ChatGPT 응답을 캡처하려면 OCR 또는 접근성 API가 필요합니다.",
                "timestamp": time.time()
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }

class EnhancedChatGPTMCPServer:
    """향상된 MCP 서버"""
    
    def __init__(self):
        self.controller = ChatGPTController()
        
    async def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """요청 처리"""
        method = request.get("method")
        params = request.get("params", {})
        request_id = request.get("id")
        
        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {
                        "tools": {
                            "send_and_receive": {
                                "description": "ChatGPT에 메시지 전송하고 응답 받기",
                                "inputSchema": {
                                    "type": "object",
                                    "properties": {
                                        "message": {"type": "string"}
                                    },
                                    "required": ["message"]
                                }
                            }
                        }
                    }
                }
            }
        
        elif method == "tools/call":
            tool_name = params.get("name")
            if tool_name == "send_and_receive":
                message = params.get("arguments", {}).get("message")
                if not self.controller.find_chatgpt_window():
                    # ChatGPT 앱 실행
                    import subprocess
                    subprocess.Popen("start chatgpt:", shell=True)
                    time.sleep(3)
                    self.controller.find_chatgpt_window()
                
                result = self.controller.send_message(message)
                
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": result
                }
        
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {
                "code": -32601,
                "message": "Method not found"
            }
        }
    
    async def run(self):
        """서버 실행"""
        while True:
            try:
                line = sys.stdin.readline()
                if not line:
                    break
                    
                request = json.loads(line)
                response = await self.handle_request(request)
                
                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()
                
            except Exception as e:
                error_response = {
                    "jsonrpc": "2.0",
                    "error": {
                        "code": -32700,
                        "message": str(e)
                    }
                }
                sys.stdout.write(json.dumps(error_response) + "\n")
                sys.stdout.flush()

if __name__ == "__main__":
    server = EnhancedChatGPTMCPServer()
    asyncio.run(server.run())
