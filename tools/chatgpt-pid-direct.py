"""
ChatGPT 양방향 통신 - 프로세스 ID 직접 사용
"""

import time
import subprocess
import sys

def send_to_gpt_by_pid(process_id, message):
    """PowerShell을 통한 직접 전송"""
    ps_script = r"""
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
    """
    
    # PowerShell 스크립트 파일로 저장
    script_path = r"D:\구매대행분석\tools\temp_send.ps1"
    with open(script_path, 'w', encoding='utf-8') as f:
        f.write(ps_script)
    
    # 실행
    cmd = f'powershell -NoProfile -ExecutionPolicy Bypass -File "{script_path}" -PID {process_id} -MSG "{message}"'
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    return "error" not in result.stderr.lower()

def test_bidirectional():
    """양방향 통신 테스트"""
    print("[ChatGPT Bidirectional Test]")
    print("=" * 40)
    
    # ChatGPT 메인 창 PID (이미 확인됨)
    CHATGPT_PID = 10780
    
    # 테스트 메시지들
    messages = [
        "Hello GPT! This is Claude testing bidirectional communication.",
        "Can you see this message?",
        "Please respond with 'OK' if you receive this."
    ]
    
    for i, msg in enumerate(messages, 1):
        print(f"\n[{i}] Sending: {msg[:50]}...")
        
        if send_to_gpt_by_pid(CHATGPT_PID, msg):
            print("    [OK] Sent successfully")
        else:
            print("    [X] Failed to send")
        
        time.sleep(2)  # 메시지 간 대기
    
    print("\n" + "=" * 40)
    print("Test complete. Check ChatGPT window for messages.")
    print("\nFor response reading, we need to:")
    print("1. Use OCR (complex)")
    print("2. Manual copy-paste (simple)")
    print("3. Web automation (reliable)")

if __name__ == "__main__":
    test_bidirectional()
