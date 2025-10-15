
    param($PID, $MSG)
    
    Add-Type @"
        using System;
        using System.Diagnostics;
        using System.Runtime.InteropServices;
        using System.Windows.Forms;
        using System.Threading;
        
        public class GPTControl {
            [DllImport("user32.dll")]
            public static extern bool SetForegroundWindow(IntPtr hWnd);
            
            [DllImport("user32.dll")]
            public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
            
            public static void SendMessage(int pid, string msg) {
                Process p = Process.GetProcessById(pid);
                if(p.MainWindowHandle != IntPtr.Zero) {
                    SetForegroundWindow(p.MainWindowHandle);
                    ShowWindow(p.MainWindowHandle, 3);
                    Thread.Sleep(500);
                    
                    Clipboard.SetText(msg);
                    SendKeys.SendWait("^v");
                    Thread.Sleep(200);
                    SendKeys.SendWait("{ENTER}");
                }
            }
        }
"@ -ReferencedAssemblies System.Windows.Forms
    
    [GPTControl]::SendMessage($PID, $MSG)
    