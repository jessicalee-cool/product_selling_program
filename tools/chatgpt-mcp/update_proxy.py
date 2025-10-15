import winreg

# 프록시 설정 업데이트
key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                    r"Software\Microsoft\Windows\CurrentVersion\Internet Settings",
                    0, winreg.KEY_SET_VALUE)
winreg.SetValueEx(key, "ProxyEnable", 0, winreg.REG_DWORD, 1)
winreg.SetValueEx(key, "ProxyServer", 0, winreg.REG_SZ, "127.0.0.1:9999")
winreg.CloseKey(key)

print("[OK] Proxy updated to 127.0.0.1:9999")
print("\nNext steps:")
print("1. Restart ChatGPT desktop app")
print("2. Open http://localhost:9998 in browser")
print("3. Check for traffic")
