param(
    [int]$ProcessId,
    [string]$Message
)

# 인코딩 설정
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

Add-Type @"
    using System;
    using System.Diagnostics;
    using System.Runtime.InteropServices;
    using System.Threading;
    using System.Windows.Forms;
    
    public class GPTAutomation {
        [DllImport("user32.dll")]
        public static extern IntPtr SetForegroundWindow(IntPtr hWnd);
        
        [DllImport("user32.dll")]
        public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
        
        public static bool SendToGPT(int processId, string message) {
            try {
                Process p = Process.GetProcessById(processId);
                if (p != null && p.MainWindowHandle != IntPtr.Zero) {
                    // 창 활성화
                    SetForegroundWindow(p.MainWindowHandle);
                    ShowWindow(p.MainWindowHandle, 3); // SW_MAXIMIZE
                    Thread.Sleep(500);
                    
                    // 클립보드에 메시지 설정
                    Clipboard.SetText(message);
                    Thread.Sleep(200);
                    
                    // 입력 필드 포커스 (Tab 여러번)
                    for(int i = 0; i < 5; i++) {
                        SendKeys.SendWait("{TAB}");
                        Thread.Sleep(50);
                    }
                    
                    // 붙여넣기
                    SendKeys.SendWait("^v");
                    Thread.Sleep(200);
                    
                    // 전송
                    SendKeys.SendWait("{ENTER}");
                    
                    return true;
                }
            } catch(Exception ex) {
                Console.WriteLine("Error: " + ex.Message);
            }
            return false;
        }
    }
"@ -ReferencedAssemblies System.Windows.Forms

# 실행
try {
    $result = [GPTAutomation]::SendToGPT($ProcessId, $Message)
    
    if ($result) {
        Write-Output "SUCCESS"
    } else {
        Write-Output "FAILED"
    }
} catch {
    Write-Output "ERROR: $_"
}
