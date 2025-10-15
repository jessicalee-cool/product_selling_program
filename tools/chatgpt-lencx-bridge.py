"""
ChatGPT Desktop App 자동화 솔루션
lencx/ChatGPT를 활용한 양방향 통신
"""

import os
import json
import time
import subprocess
from pathlib import Path

class ChatGPTDesktopBridge:
    def __init__(self):
        # lencx/ChatGPT 설정 경로
        self.config_path = Path.home() / ".chatgpt"
        self.scripts_path = self.config_path / "scripts"
        
        # 스크립트 디렉토리 생성
        self.scripts_path.mkdir(parents=True, exist_ok=True)
        
    def install_lencx_chatgpt(self):
        """lencx/ChatGPT 설치"""
        print("[1] Installing lencx/ChatGPT Desktop...")
        
        # Windows용 설치 명령
        cmd = "winget install --id=lencx.ChatGPT -e"
        subprocess.run(cmd, shell=True)
        
        print("[OK] Installation complete")
        
    def create_automation_script(self):
        """자동화 스크립트 생성"""
        script_content = '''
// ChatGPT 자동화 스크립트
// 메시지 송수신을 위한 WebSocket 서버와 통신

(function() {
    const ws = new WebSocket('ws://localhost:8765');
    
    ws.onopen = function() {
        console.log('[ChatGPT Bridge] Connected to control server');
    };
    
    ws.onmessage = function(event) {
        const data = JSON.parse(event.data);
        
        if(data.type === 'send_message') {
            // 메시지 입력
            const textarea = document.querySelector('textarea');
            if(textarea) {
                textarea.value = data.message;
                textarea.dispatchEvent(new Event('input', {bubbles: true}));
                
                // Enter 키 전송
                setTimeout(() => {
                    const button = textarea.parentElement.querySelector('button');
                    if(button) button.click();
                }, 100);
            }
        }
        
        if(data.type === 'get_response') {
            // 마지막 응답 가져오기
            const messages = document.querySelectorAll('[data-message-author-role="assistant"]');
            if(messages.length > 0) {
                const lastMessage = messages[messages.length - 1].textContent;
                ws.send(JSON.stringify({
                    type: 'response',
                    message: lastMessage
                }));
            }
        }
    };
    
    // 응답 감지
    const observer = new MutationObserver(function(mutations) {
        mutations.forEach(function(mutation) {
            if(mutation.addedNodes.length > 0) {
                const assistantMessages = document.querySelectorAll('[data-message-author-role="assistant"]');
                if(assistantMessages.length > 0) {
                    const lastMessage = assistantMessages[assistantMessages.length - 1].textContent;
                    ws.send(JSON.stringify({
                        type: 'new_response',
                        message: lastMessage
                    }));
                }
            }
        });
    });
    
    observer.observe(document.body, {childList: true, subtree: true});
})();
'''
        
        # 스크립트 저장
        script_path = self.scripts_path / "automation.js"
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(script_content)
            
        print(f"[OK] Automation script created: {script_path}")
        
    def configure_app(self):
        """앱 설정"""
        config = {
            "origin": "https://chatgpt.com",
            "ua": "",
            "scripts": ["automation.js"],
            "stay_on_top": False,
            "theme": "Auto"
        }
        
        config_file = self.config_path / "config.json"
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
            
        print(f"[OK] Configuration saved: {config_file}")
        
    def start_websocket_server(self):
        """WebSocket 서버 시작"""
        server_code = '''
import asyncio
import websockets
import json

class ChatGPTServer:
    def __init__(self):
        self.clients = set()
        self.responses = []
        
    async def handler(self, websocket, path):
        self.clients.add(websocket)
        try:
            async for message in websocket:
                data = json.loads(message)
                
                if data['type'] == 'new_response':
                    self.responses.append(data['message'])
                    print(f"[GPT Response]: {data['message'][:100]}...")
                    
                # 다른 클라이언트에게 브로드캐스트
                for client in self.clients:
                    if client != websocket:
                        await client.send(message)
                        
        finally:
            self.clients.remove(websocket)
            
    async def send_message(self, message):
        """ChatGPT에 메시지 전송"""
        data = json.dumps({
            'type': 'send_message',
            'message': message
        })
        
        for client in self.clients:
            await client.send(data)
            
    def start(self):
        start_server = websockets.serve(self.handler, "localhost", 8765)
        asyncio.get_event_loop().run_until_complete(start_server)
        print("[ChatGPT Bridge Server] Running on ws://localhost:8765")
        asyncio.get_event_loop().run_forever()

if __name__ == "__main__":
    server = ChatGPTServer()
    server.start()
'''
        
        server_path = self.config_path / "server.py"
        with open(server_path, 'w', encoding='utf-8') as f:
            f.write(server_code)
            
        print(f"[OK] WebSocket server created: {server_path}")
        
        # 서버 실행
        subprocess.Popen([
            "python", str(server_path)
        ], creationflags=subprocess.CREATE_NEW_CONSOLE)
        
        print("[OK] WebSocket server started")

# 실행
if __name__ == "__main__":
    bridge = ChatGPTDesktopBridge()
    
    print("\n=== ChatGPT Desktop Bridge Setup ===\n")
    
    # 1. lencx/ChatGPT 설치
    response = input("Install lencx/ChatGPT? (y/n): ")
    if response.lower() == 'y':
        bridge.install_lencx_chatgpt()
    
    # 2. 자동화 스크립트 생성
    bridge.create_automation_script()
    
    # 3. 앱 설정
    bridge.configure_app()
    
    # 4. WebSocket 서버 시작
    bridge.start_websocket_server()
    
    print("\n[SUCCESS] ChatGPT Desktop Bridge is ready!")
    print("1. Start lencx/ChatGPT Desktop app")
    print("2. The automation script will be injected automatically")
    print("3. You can now control ChatGPT programmatically!")
