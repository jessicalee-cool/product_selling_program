# Simple PowerShell script to send message to ChatGPT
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
        
        [DllImport("user32.dll")]
        public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
        
        public static void Send(string msg) {
            Process[] procs = Process.GetProcessesByName("ChatGPT");
            if(procs.Length > 0 && procs[0].MainWindowHandle != IntPtr.Zero) {
                SetForegroundWindow(procs[0].MainWindowHandle);
                ShowWindow(procs[0].MainWindowHandle, 3);
                Thread.Sleep(500);
                
                Clipboard.SetText(msg);
                Thread.Sleep(200);
                SendKeys.SendWait("^v");
                Thread.Sleep(200);
                SendKeys.SendWait("{ENTER}");
            }
        }
    }
"@ -ReferencedAssemblies System.Windows.Forms

[ChatGPT]::Send($Message)
Write-Host "Sent: $Message"
