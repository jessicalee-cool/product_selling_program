param($Message)

# NoProfile로 실행시 인코딩 설정
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

Add-Type @"
    using System;
    using System.Runtime.InteropServices;
    using System.Diagnostics;
    using System.Threading;
    using System.Windows.Forms;
    
    public class ChatGPTAutomation {
        [DllImport("user32.dll")]
        public static extern IntPtr FindWindow(string lpClassName, string lpWindowName);
        
        [DllImport("user32.dll")]
        public static extern IntPtr FindWindowEx(IntPtr hwndParent, IntPtr hwndChildAfter, string lpszClass, string lpszWindow);
        
        [DllImport("user32.dll")]
        public static extern bool SetForegroundWindow(IntPtr hWnd);
        
        [DllImport("user32.dll")]
        public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
        
        [DllImport("user32.dll")]
        public static extern int GetWindowText(IntPtr hWnd, System.Text.StringBuilder text, int count);
        
        [DllImport("user32.dll")]
        public static extern bool EnumWindows(EnumWindowsProc enumProc, IntPtr lParam);
        
        public delegate bool EnumWindowsProc(IntPtr hWnd, IntPtr lParam);
        
        public static IntPtr FindChatGPTWindow() {
            IntPtr foundWindow = IntPtr.Zero;
            
            EnumWindows((hWnd, lParam) => {
                System.Text.StringBuilder sb = new System.Text.StringBuilder(256);
                GetWindowText(hWnd, sb, 256);
                string title = sb.ToString();
                
                // ChatGPT 창 찾기 (다양한 패턴)
                if (title.Contains("ChatGPT") || 
                    title.Contains("OpenAI") || 
                    title.Contains("GPT")) {
                    foundWindow = hWnd;
                    return false; // 찾았으면 중지
                }
                return true; // 계속 검색
            }, IntPtr.Zero);
            
            return foundWindow;
        }
        
        public static bool SendMessageToChatGPT(string message) {
            try {
                // 프로세스로 찾기
                Process[] processes = Process.GetProcesses();
                foreach(Process p in processes) {
                    if(p.ProcessName.ToLower().Contains("chatgpt")) {
                        if(p.MainWindowHandle != IntPtr.Zero) {
                            SetForegroundWindow(p.MainWindowHandle);
                            ShowWindow(p.MainWindowHandle, 3);
                            Thread.Sleep(500);
                            
                            Clipboard.SetText(message);
                            Thread.Sleep(200);
                            
                            // Tab 키로 입력 필드 포커스
                            SendKeys.SendWait("{TAB}");
                            Thread.Sleep(100);
                            SendKeys.SendWait("{TAB}");
                            Thread.Sleep(100);
                            
                            // 붙여넣기 및 전송
                            SendKeys.SendWait("^v");
                            Thread.Sleep(200);
                            SendKeys.SendWait("{ENTER}");
                            
                            return true;
                        }
                    }
                }
                
                // 프로세스로 못 찾으면 윈도우 제목으로 검색
                IntPtr hwnd = FindChatGPTWindow();
                if(hwnd != IntPtr.Zero) {
                    SetForegroundWindow(hwnd);
                    ShowWindow(hwnd, 3);
                    Thread.Sleep(500);
                    
                    Clipboard.SetText(message);
                    SendKeys.SendWait("^v");
                    Thread.Sleep(200);
                    SendKeys.SendWait("{ENTER}");
                    
                    return true;
                }
                
                return false;
            } catch(Exception ex) {
                Console.WriteLine("Error: " + ex.Message);
                return false;
            }
        }
    }
"@ -ReferencedAssemblies System.Windows.Forms

# 실행
try {
    $result = [ChatGPTAutomation]::SendMessageToChatGPT($Message)
    
    if ($result) {
        Write-Output "SUCCESS"
    } else {
        # ChatGPT 프로세스 확인
        $gptProcess = Get-Process | Where-Object {$_.ProcessName -like "*ChatGPT*"}
        if ($gptProcess) {
            Write-Output "PROCESS_FOUND_BUT_FAILED"
        } else {
            Write-Output "CHATGPT_NOT_RUNNING"
        }
    }
} catch {
    Write-Output "ERROR: $_"
}
