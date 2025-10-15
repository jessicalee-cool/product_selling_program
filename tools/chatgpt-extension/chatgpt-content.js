// ChatGPT 페이지 자동화 스크립트
console.log('🚀 ChatGPT-Claude Bridge 활성화');

class ChatGPTAutomation {
    constructor() {
        this.wsConnection = null;
        this.initWebSocket();
        this.observeMessages();
    }
    
    // WebSocket 서버 연결 (Claude와 통신)
    initWebSocket() {
        try {
            this.wsConnection = new WebSocket('ws://localhost:8765');
            
            this.wsConnection.onopen = () => {
                console.log('✅ WebSocket 연결 성공');
                this.sendStatus('connected');
            };
            
            this.wsConnection.onmessage = (event) => {
                const data = JSON.parse(event.data);
                if (data.type === 'send_message') {
                    this.sendMessage(data.message);
                }
            };
            
            this.wsConnection.onerror = (error) => {
                console.error('❌ WebSocket 오류:', error);
            };
            
        } catch (error) {
            console.error('WebSocket 초기화 실패:', error);
        }
    }
    
    // 메시지 전송
    sendMessage(message) {
        try {
            // 입력 필드 찾기
            const textarea = document.querySelector('textarea[placeholder*="Message"]') ||
                           document.querySelector('[contenteditable="true"]') ||
                           document.querySelector('textarea');
            
            if (textarea) {
                // React 이벤트 트리거
                const nativeInputValueSetter = Object.getOwnPropertyDescriptor(
                    window.HTMLTextAreaElement.prototype, 
                    'value'
                ).set;
                
                nativeInputValueSetter.call(textarea, message);
                
                const inputEvent = new Event('input', { bubbles: true });
                textarea.dispatchEvent(inputEvent);
                
                // Enter 키 전송
                setTimeout(() => {
                    const enterEvent = new KeyboardEvent('keydown', {
                        key: 'Enter',
                        code: 'Enter',
                        keyCode: 13,
                        bubbles: true
                    });
                    textarea.dispatchEvent(enterEvent);
                    
                    console.log('✅ 메시지 전송:', message.substring(0, 50) + '...');
                }, 100);
            }
        } catch (error) {
            console.error('메시지 전송 실패:', error);
        }
    }
    
    // 응답 감지
    observeMessages() {
        const observer = new MutationObserver((mutations) => {
            mutations.forEach((mutation) => {
                if (mutation.type === 'childList') {
                    // ChatGPT 응답 감지
                    const messages = document.querySelectorAll('[data-message-author-role="assistant"]');
                    if (messages.length > 0) {
                        const lastMessage = messages[messages.length - 1];
                        const text = lastMessage.innerText;
                        
                        if (text && this.lastSentText !== text) {
                            this.lastSentText = text;
                            this.sendToClaude(text);
                        }
                    }
                }
            });
        });
        
        // 대화 영역 관찰
        observer.observe(document.body, {
            childList: true,
            subtree: true
        });
    }
    
    // Claude로 응답 전송
    sendToClaude(response) {
        if (this.wsConnection && this.wsConnection.readyState === WebSocket.OPEN) {
            this.wsConnection.send(JSON.stringify({
                type: 'response',
                message: response
            }));
            console.log('✅ Claude로 응답 전송');
        }
    }
    
    // 상태 전송
    sendStatus(status) {
        if (this.wsConnection && this.wsConnection.readyState === WebSocket.OPEN) {
            this.wsConnection.send(JSON.stringify({
                type: 'status',
                status: status
            }));
        }
    }
}

// 페이지 로드 완료 후 실행
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        new ChatGPTAutomation();
    });
} else {
    new ChatGPTAutomation();
}