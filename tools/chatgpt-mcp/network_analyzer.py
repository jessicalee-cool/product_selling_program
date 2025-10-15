#!/usr/bin/env python3
"""
ChatGPT Network Traffic Analyzer
WebSocket과 HTTP 트래픽 분석을 통한 ChatGPT 통신 리버스 엔지니어링
"""

def print_setup_guide():
    """설정 가이드"""
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║     ChatGPT Network Traffic Analyzer Setup Guide            ║
    ╚══════════════════════════════════════════════════════════════╝
    
    📋 필요한 도구:
    ├── mitmproxy (설치 완료!)
    ├── Wireshark (선택사항)
    └── Fiddler (대안)
    
    🔧 설정 단계:
    
    1️⃣ mitmproxy 인증서 설치:
       > mitmweb
       브라우저에서 http://mitm.it 접속
       Windows 인증서 다운로드 및 설치
    
    2️⃣ Windows 프록시 설정:
       설정 > 네트워크 및 인터넷 > 프록시
       수동 프록시 설정: ON
       주소: 127.0.0.1
       포트: 8080
    
    3️⃣ mitmproxy 실행:
       > mitmweb
       (웹 인터페이스가 자동으로 열립니다)
    
    4️⃣ ChatGPT 데스크톱 앱 실행:
       - 로그인하고 메시지 주고받기
       - mitmweb에서 트래픽 확인
    
    5️⃣ WebSocket 트래픽 찾기:
       - wss://로 시작하는 연결 찾기
       - 메시지 페이로드 구조 분석
       - 인증 토큰 확인
    
    ════════════════════════════════════════════════════════════════
    
    💡 분석 팁:
    
    • HTTP 요청에서 Authorization 헤더 찾기
    • WebSocket 메시지의 JSON 구조 파악
    • 메시지 ID와 대화 ID 패턴 이해
    • 스트리밍 응답 처리 방식 확인
    
    ════════════════════════════════════════════════════════════════
    
    🎯 최종 목표:
    
    1. WebSocket URL 확인
    2. 인증 방식 파악
    3. 메시지 형식 이해
    4. 직접 WebSocket 클라이언트 구현
    
    ════════════════════════════════════════════════════════════════
    """)

def start_mitmweb():
    """mitmweb 시작"""
    import subprocess
    import webbrowser
    import time
    
    print("Starting mitmweb...")
    process = subprocess.Popen(["mitmweb", "--set", "confdir=."], 
                              stdout=subprocess.PIPE, 
                              stderr=subprocess.PIPE)
    
    time.sleep(3)
    webbrowser.open("http://localhost:8081")
    
    print("mitmweb is running!")
    print("Open ChatGPT desktop app and check the traffic in browser")
    
    try:
        process.wait()
    except KeyboardInterrupt:
        process.terminate()
        print("\nmitmweb stopped")

def analyze_captured_data():
    """캡처된 데이터 분석 도구"""
    print("""
    📊 데이터 분석 체크리스트:
    
    ✅ HTTP 요청 분석:
    □ Login endpoint URL
    □ Authorization header format
    □ Session/Cookie management
    □ API version information
    
    ✅ WebSocket 분석:
    □ Connection URL pattern
    □ Handshake headers
    □ Message format (JSON structure)
    □ Event types (message, typing, etc.)
    
    ✅ 인증 플로우:
    □ Initial auth request
    □ Token response format
    □ Token refresh mechanism
    □ Session persistence
    
    ✅ 메시지 구조:
    □ Send message format
    □ Receive message format
    □ Conversation/Thread IDs
    □ Streaming vs complete responses
    """)

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "setup":
            print_setup_guide()
        elif sys.argv[1] == "start":
            start_mitmweb()
        elif sys.argv[1] == "analyze":
            analyze_captured_data()
    else:
        print("ChatGPT Network Traffic Analyzer")
        print("="*50)
        print("\nUsage:")
        print("  python network_analyzer.py setup   - 설정 가이드")
        print("  python network_analyzer.py start   - mitmweb 시작")
        print("  python network_analyzer.py analyze - 분석 체크리스트")
        print("\n권장 순서: setup → start → analyze")
