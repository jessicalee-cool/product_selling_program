param($Message)

# ChatGPT 데스크톱 앱 실행 확인 및 시작
$chatgptProcess = Get-Process | Where-Object {$_.ProcessName -like "*ChatGPT*" -or $_.MainWindowTitle -like "*ChatGPT*"}

if (-not $chatgptProcess) {
    Write-Host "Starting ChatGPT Desktop App..."
    Start-Process "chatgpt" -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 3
}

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
        
        [DllImport("user32.dll", CharSet = CharSet.Auto)]
        public static extern IntPtr FindWindowEx(IntPtr hwndParent, IntPtr hwndChildAfter, string lpszClass, string lpszWindow);
        
        public static bool SendMessageToChatGPT(string message) {
            // 다양한 창 제목 시도
            string[] titles = {
                "ChatGPT", 
                "ChatGPT Desktop", 
                "OpenAI ChatGPT",
                "ChatGPT - 구매대행",
                "구매대행테이터 수집"
            };
            
            foreach(string title in titles) {
                IntPtr hwnd = FindWindow(null, title);
                if(hwnd == IntPtr.Zero) {
                    // 부분 일치 검색
                    hwnd = FindWindowEx(IntPtr.Zero, IntPtr.Zero, null, null);
                    while(hwnd != IntPtr.Zero) {
                        System.Text.StringBuilder windowText = new System.Text.StringBuilder(256);
                        GetWindowText(hwnd, windowText, 256);
                        if(windowText.ToString().Contains("ChatGPT") || 
                           windowText.ToString().Contains("구매대행")) {
                            break;
                        }
                        hwnd = FindWindowEx(IntPtr.Zero, hwnd, null, null);
                    }
                }
                
                if(hwnd != IntPtr.Zero) {
                    SetForegroundWindow(hwnd);
                    ShowWindow(hwnd, 3); // SW_MAXIMIZE
                    Thread.Sleep(500);
                    
                    // 텍스트 입력
                    Clipboard.SetText(message);
                    SendKeys.SendWait("^a");  // 전체 선택
                    Thread.Sleep(100);
                    SendKeys.SendWait("^v");  // 붙여넣기
                    Thread.Sleep(100);
                    SendKeys.SendWait("{ENTER}");
                    
                    return true;
                }
            }
            
            return false;
        }
        
        [DllImport("user32.dll", CharSet = CharSet.Auto)]
        public static extern int GetWindowText(IntPtr hWnd, System.Text.StringBuilder lpString, int nMaxCount);
    }
"@ -ReferencedAssemblies System.Windows.Forms

# 실행
$result = [ChatGPTAutomation]::SendMessageToChatGPT($Message)

if ($result) {
    Write-Output "SUCCESS"
} else {
    Write-Output "FAILED - ChatGPT window not found"
}
