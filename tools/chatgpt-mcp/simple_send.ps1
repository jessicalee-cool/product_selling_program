# Simple ChatGPT Message Sender
param([string]$Message)

Add-Type @"
    using System;
    using System.Runtime.InteropServices;
    using System.Threading;
    using System.Windows.Forms;
    using System.Diagnostics;
    
    public class ChatGPT {
        [DllImport("user32.dll")]
        public static extern bool SetForegroundWindow(IntPtr hWnd);
        
        public static bool Send(string msg) {
            Process[] procs = Process.GetProcessesByName("ChatGPT");
            if(procs.Length > 0) {
                IntPtr hwnd = procs[0].MainWindowHandle;
                if(hwnd != IntPtr.Zero) {
                    SetForegroundWindow(hwnd);
                    Thread.Sleep(500);
                    Clipboard.SetText(msg);
                    Thread.Sleep(200);
                    SendKeys.SendWait("^v");
                    Thread.Sleep(200);
                    SendKeys.SendWait("{ENTER}");
                    return true;
                }
            }
            return false;
        }
    }
"@ -ReferencedAssemblies System.Windows.Forms

if([ChatGPT]::Send($Message)) {
    Write-Host "SUCCESS: Message sent to ChatGPT" -ForegroundColor Green
    Write-Host "Please wait for response and copy it manually (Ctrl+A, Ctrl+C)" -ForegroundColor Yellow
} else {
    Write-Host "FAILED: Could not send message" -ForegroundColor Red
}
