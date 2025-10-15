import winreg
import subprocess

def enable_proxy():
    """Windows 프록시 설정 활성화"""
    try:
        # 레지스트리 키 열기
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                            r"Software\Microsoft\Windows\CurrentVersion\Internet Settings",
                            0, winreg.KEY_SET_VALUE)
        
        # 프록시 활성화
        winreg.SetValueEx(key, "ProxyEnable", 0, winreg.REG_DWORD, 1)
        
        # 프록시 서버 설정
        winreg.SetValueEx(key, "ProxyServer", 0, winreg.REG_SZ, "127.0.0.1:8888")
        
        winreg.CloseKey(key)
        
        print("✅ Proxy enabled successfully!")
        print("   Server: 127.0.0.1:8888")
        
        # 시스템에 알림
        subprocess.run(["powershell", "-Command", 
                       "[System.Net.WebRequest]::DefaultWebProxy = New-Object System.Net.WebProxy('http://127.0.0.1:8888')"],
                      capture_output=True)
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def check_proxy():
    """현재 프록시 설정 확인"""
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\Microsoft\Windows\CurrentVersion\Internet Settings",
                            0, winreg.KEY_READ)
        
        enabled = winreg.QueryValueEx(key, "ProxyEnable")[0]
        server = winreg.QueryValueEx(key, "ProxyServer")[0]
        
        print(f"Proxy Enabled: {enabled == 1}")
        print(f"Proxy Server: {server}")
        
        winreg.CloseKey(key)
        
    except Exception as e:
        print(f"Error checking proxy: {e}")

if __name__ == "__main__":
    print("=== Windows Proxy Setup ===\n")
    
    # 프록시 활성화
    if enable_proxy():
        print("\n📌 Next steps:")
        print("1. Restart ChatGPT desktop app")
        print("2. Check http://localhost:8889 for traffic")
        print("3. If no traffic, app may have certificate pinning")
    
    print("\n=== Current Settings ===")
    check_proxy()
