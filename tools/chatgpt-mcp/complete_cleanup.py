import winreg
import subprocess

def complete_proxy_cleanup():
    """프록시 관련 모든 설정 완전 제거"""
    
    print("=" * 50)
    print(" COMPLETE PROXY CLEANUP")
    print("=" * 50)
    
    try:
        # 레지스트리 키 열기
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                            r"Software\Microsoft\Windows\CurrentVersion\Internet Settings",
                            0, winreg.KEY_SET_VALUE | winreg.KEY_READ)
        
        # 1. ProxyEnable 비활성화
        winreg.SetValueEx(key, "ProxyEnable", 0, winreg.REG_DWORD, 0)
        print("[OK] ProxyEnable set to 0")
        
        # 2. ProxyServer 값 제거
        try:
            winreg.DeleteValue(key, "ProxyServer")
            print("[OK] ProxyServer deleted")
        except:
            # 이미 없으면 무시
            print("[OK] ProxyServer already removed")
        
        # 3. AutoConfigURL 제거 (있을 경우)
        try:
            winreg.DeleteValue(key, "AutoConfigURL")
            print("[OK] AutoConfigURL deleted")
        except:
            print("[OK] AutoConfigURL not found")
        
        winreg.CloseKey(key)
        
    except Exception as e:
        print(f"[ERROR] Registry cleanup failed: {e}")
    
    # 4. WinHTTP 프록시 초기화
    print("\n[*] Resetting WinHTTP proxy...")
    subprocess.run(["netsh", "winhttp", "reset", "proxy"], capture_output=True)
    print("[OK] WinHTTP proxy reset")
    
    # 5. 최종 확인
    print("\n" + "=" * 50)
    print(" VERIFICATION")
    print("=" * 50)
    
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\Microsoft\Windows\CurrentVersion\Internet Settings",
                            0, winreg.KEY_READ)
        
        # ProxyEnable 확인
        try:
            enabled = winreg.QueryValueEx(key, "ProxyEnable")[0]
            print(f"ProxyEnable: {enabled} (0 = disabled)")
        except:
            print("ProxyEnable: Not found")
        
        # ProxyServer 확인
        try:
            server = winreg.QueryValueEx(key, "ProxyServer")[0]
            print(f"ProxyServer: {server} (SHOULD BE REMOVED!)")
        except:
            print("ProxyServer: Not found (GOOD!)")
        
        winreg.CloseKey(key)
        
    except Exception as e:
        print(f"[ERROR] Verification failed: {e}")
    
    print("\n" + "=" * 50)
    print(" CLEANUP COMPLETE!")
    print("=" * 50)
    print("\nYour internet settings are back to normal.")
    print("Please restart any browsers or applications.")

if __name__ == "__main__":
    complete_proxy_cleanup()
