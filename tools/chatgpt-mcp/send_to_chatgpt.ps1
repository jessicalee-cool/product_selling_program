param($Message)

# 인코딩 설정
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

Add-Type @"
    using System;
    using System.Runtime.InteropServices;
    using System.Threading;
    using System.Windows.Forms;
    
    public class ChatGPTAutomation {
        [DllImport("user32.dll")]
        public static extern IntPtr FindWindow(string lpClassName, string lpWindowName);
        
        [DllImport("user32.dll")]
        public static extern bool SetForegroundWindow(IntPtr hWnd);
        
        [DllImport("user32.dll")]
        public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
        
        public static bool SendMessageToChatGPT(string message) {
            // ChatGPT 창 찾기 - 정확한 제목으로
            IntPtr hwnd = FindWindow(null, "ChatGPT");
            
            if(hwnd == IntPtr.Zero) {
                // 다른 제목들도 시도
                string[] titles = {"ChatGPT Desktop", "OpenAI ChatGPT", "ChatGPT - New chat"};
                foreach(string title in titles) {
                    hwnd = FindWindow(null, title);
                    if(hwnd != IntPtr.Zero) break;
                }
            }
            
            if(hwnd != IntPtr.Zero) {
                // 창 활성화
                SetForegroundWindow(hwnd);
                ShowWindow(hwnd, 3); // SW_MAXIMIZE
                Thread.Sleep(1000);
                
                // 클립보드에 텍스트 설정
                try {
                    Clipboard.SetText(message);
                    Thread.Sleep(200);
                    
                    // 입력 필드로 포커스 이동 (Tab 키 사용)
                    SendKeys.SendWait("{TAB}");
                    Thread.Sleep(100);
                    SendKeys.SendWait("{TAB}");
                    Thread.Sleep(100);
                    
                    // 텍스트 붙여넣기
                    SendKeys.SendWait("^v");
                    Thread.Sleep(200);
                    
                    // 엔터로 전송
                    SendKeys.SendWait("{ENTER}");
                    
                    return true;
                } catch {
                    return false;
                }
            }
            
            return false;
        }
    }
"@ -ReferencedAssemblies System.Windows.Forms

# 실행
try {
    $result = [ChatGPTAutomation]::SendMessageToChatGPT($Message)
    
    if ($result) {
        Write-Output "SUCCESS"
    } else {
        Write-Output "FAILED"
    }
} catch {
    Write-Output "ERROR: $_"
}
