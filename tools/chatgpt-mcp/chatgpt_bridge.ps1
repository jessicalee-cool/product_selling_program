# ChatGPT Bridge - Enhanced Response Capture
param(
    [string]$Message,
    [string]$Mode = "send_receive"
)

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

Add-Type @"
    using System;
    using System.Runtime.InteropServices;
    using System.Threading;
    using System.Windows.Forms;
    using System.Diagnostics;
    using System.Text.RegularExpressions;
    
    public class ChatGPTBridge {
        [DllImport("user32.dll")]
        public static extern IntPtr FindWindow(string lpClassName, string lpWindowName);
        
        [DllImport("user32.dll")]
        public static extern bool SetForegroundWindow(IntPtr hWnd);
        
        [DllImport("user32.dll")]
        public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
        
        [DllImport("user32.dll", CharSet = CharSet.Auto)]
        public static extern IntPtr SendMessage(IntPtr hWnd, uint Msg, IntPtr wParam, IntPtr lParam);
        
        private static string lastMessage = "";
        private static string previousClipboard = "";
        
        public static IntPtr FindChatGPTWindow() {
            Process[] processes = Process.GetProcessesByName("ChatGPT");
            foreach(Process p in processes) {
                if(p.MainWindowHandle != IntPtr.Zero) {
                    return p.MainWindowHandle;
                }
            }
            return IntPtr.Zero;
        }
        
        public static bool SendMessage(string message) {
            IntPtr hwnd = FindChatGPTWindow();
            
            if(hwnd == IntPtr.Zero) {
                return false;
            }
            
            lastMessage = message;
            
            // Save current clipboard
            try {
                previousClipboard = Clipboard.GetText();
            } catch {
                previousClipboard = "";
            }
            
            SetForegroundWindow(hwnd);
            ShowWindow(hwnd, 3);
            Thread.Sleep(1000);
            
            try {
                // Clear input field first
                SendKeys.SendWait("^a");
                Thread.Sleep(100);
                SendKeys.SendWait("{DEL}");
                Thread.Sleep(200);
                
                // Type the message using clipboard
                Clipboard.SetText(message);
                Thread.Sleep(200);
                SendKeys.SendWait("^v");
                Thread.Sleep(300);
                
                // Send with Enter
                SendKeys.SendWait("{ENTER}");
                Thread.Sleep(500);
                
                return true;
            } catch {
                return false;
            }
        }
        
        public static string GetResponse() {
            IntPtr hwnd = FindChatGPTWindow();
            
            if(hwnd == IntPtr.Zero) {
                return "ERROR: Window not found";
            }
            
            SetForegroundWindow(hwnd);
            
            // Wait for ChatGPT to type response
            Thread.Sleep(10000); // 10 seconds for response
            
            try {
                // Try multiple times to capture response
                string capturedText = "";
                for(int i = 0; i < 3; i++) {
                    // Select all and copy
                    SendKeys.SendWait("^a");
                    Thread.Sleep(500);
                    SendKeys.SendWait("^c");
                    Thread.Sleep(500);
                    
                    capturedText = Clipboard.GetText();
                    
                    // Check if we got new content
                    if(!string.IsNullOrEmpty(capturedText) && capturedText != previousClipboard) {
                        break;
                    }
                    
                    Thread.Sleep(1000);
                }
                
                // Parse the response
                if(!string.IsNullOrEmpty(capturedText)) {
                    // Split by our message to find what comes after
                    if(!string.IsNullOrEmpty(lastMessage)) {
                        int lastIndex = capturedText.LastIndexOf(lastMessage);
                        if(lastIndex >= 0) {
                            string afterMessage = capturedText.Substring(lastIndex + lastMessage.Length).Trim();
                            
                            // Clean up the response
                            afterMessage = afterMessage.Replace("\r", "");
                            
                            // Remove UI elements (copy button text, etc)
                            string[] lines = afterMessage.Split('\n');
                            System.Collections.Generic.List<string> cleanLines = new System.Collections.Generic.List<string>();
                            
                            foreach(string line in lines) {
                                string trimmed = line.Trim();
                                // Skip empty lines and UI elements
                                if(!string.IsNullOrEmpty(trimmed) && 
                                   !trimmed.StartsWith("Copy") && 
                                   !trimmed.StartsWith("Share") &&
                                   !trimmed.StartsWith("Regenerate")) {
                                    cleanLines.Add(trimmed);
                                }
                            }
                            
                            return string.Join(" ", cleanLines.ToArray());
                        }
                    }
                    
                    // Fallback: return last non-empty line
                    string[] allLines = capturedText.Split('\n');
                    for(int i = allLines.Length - 1; i >= 0; i--) {
                        string line = allLines[i].Trim();
                        if(!string.IsNullOrEmpty(line)) {
                            return line;
                        }
                    }
                }
                
                return "No response captured";
            } catch(Exception ex) {
                return "ERROR: " + ex.Message;
            }
        }
        
        public static string SendAndReceive(string message) {
            if(!SendMessage(message)) {
                return "ERROR: Failed to send message";
            }
            
            return GetResponse();
        }
    }
"@ -ReferencedAssemblies System.Windows.Forms

# Execute
try {
    $result = ""
    
    switch($Mode) {
        "send_only" {
            $success = [ChatGPTBridge]::SendMessage($Message)
            $result = @{
                status = if($success) { "SUCCESS" } else { "FAILED" }
                message = if($success) { "Message sent successfully" } else { "Failed to send" }
            } | ConvertTo-Json
        }
        
        "receive_only" {
            $response = [ChatGPTBridge]::GetResponse()
            $result = @{
                status = "SUCCESS"
                response = $response
            } | ConvertTo-Json
        }
        
        "send_receive" {
            $response = [ChatGPTBridge]::SendAndReceive($Message)
            $result = @{
                status = if($response -like "ERROR:*") { "FAILED" } else { "SUCCESS" }
                request = $Message
                response = $response
            } | ConvertTo-Json
        }
    }
    
    Write-Output $result
    
} catch {
    $errorResult = @{
        status = "ERROR"
        message = $_.ToString()
    } | ConvertTo-Json
    Write-Output $errorResult
}
