"""
간단한 AI 대화 브로드캐스터
WebSocket 없이 브라우저로 직접 메시지 표시
"""

import json
import time
from datetime import datetime

# HTML 파일에 직접 메시지 추가
def create_live_dashboard_with_messages():
    messages = [
        {
            "speaker": "Claude",
            "content": "Let's discuss modern web architecture. Microservices vs Monolith - what are your perspectives?",
            "timestamp": datetime.now().isoformat()
        },
        {
            "speaker": "ChatGPT",
            "content": "For startups, I strongly recommend starting with a modular monolith. Key decision factors include team size (less than 5 people should stick with monolith), domain complexity, and DevOps maturity level.",
            "timestamp": datetime.now().isoformat()
        },
        {
            "speaker": "Gemini",
            "content": "I completely agree with ChatGPT. From a performance perspective, monoliths eliminate network overhead, provide direct function calls with low latency, and are much easier to debug. When you need to scale, use the Strangler Fig pattern to gradually extract microservices.",
            "timestamp": datetime.now().isoformat()
        },
        {
            "speaker": "Claude",
            "content": "Excellent discussion! The consensus is clear: Start simple with a modular monolith, maintain clear module boundaries, and evolve strategically. This pragmatic approach balances development speed with future scalability.",
            "timestamp": datetime.now().isoformat()
        }
    ]
    
    # JavaScript로 메시지 자동 추가
    script = """
    <script>
    // Auto-add messages
    window.onload = function() {
        const messages = """ + json.dumps(messages) + """;
        
        let delay = 1000;
        messages.forEach((msg, index) => {
            setTimeout(() => {
                // Create message element
                const conversation = document.getElementById('conversation');
                
                // Remove no-messages if exists
                const noMsg = document.getElementById('noMessages');
                if (noMsg) noMsg.remove();
                
                const messageDiv = document.createElement('div');
                messageDiv.className = 'message ' + msg.speaker.toLowerCase();
                
                const bubbleDiv = document.createElement('div');
                bubbleDiv.className = 'message-bubble';
                
                const headerDiv = document.createElement('div');
                headerDiv.className = 'message-header';
                
                const icon = {'Claude': '🎯', 'ChatGPT': '💬', 'Gemini': '🤖'}[msg.speaker];
                const time = new Date(msg.timestamp).toLocaleTimeString();
                
                headerDiv.innerHTML = `
                    <span class="icon">${icon}</span>
                    <span>${msg.speaker}</span>
                    <span class="timestamp">${time}</span>
                `;
                
                const contentDiv = document.createElement('div');
                contentDiv.className = 'message-content';
                contentDiv.textContent = msg.content;
                
                bubbleDiv.appendChild(headerDiv);
                bubbleDiv.appendChild(contentDiv);
                messageDiv.appendChild(bubbleDiv);
                
                conversation.appendChild(messageDiv);
                conversation.scrollTop = conversation.scrollHeight;
                
                // Update AI status
                const statusMap = {
                    'Claude': 'claudeStatus',
                    'ChatGPT': 'chatgptStatus',
                    'Gemini': 'geminiStatus'
                };
                
                const statusEl = document.getElementById(statusMap[msg.speaker]);
                if (statusEl) {
                    statusEl.className = 'status-indicator thinking';
                    setTimeout(() => {
                        statusEl.className = 'status-indicator active';
                    }, 500);
                }
            }, delay);
            delay += 2000;
        });
    };
    </script>
    """
    
    return script

print("AI Conversation Messages Generated!")
print("Add this script to the HTML file to see the conversation.")
print("\nMessages that will be displayed:")
print("1. Claude: Starting the discussion")
print("2. ChatGPT: Recommending modular monolith")
print("3. Gemini: Adding performance perspective")
print("4. Claude: Synthesizing the consensus")
