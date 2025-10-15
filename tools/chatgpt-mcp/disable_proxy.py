import winreg

# 프록시 비활성화
key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                    r"Software\Microsoft\Windows\CurrentVersion\Internet Settings",
                    0, winreg.KEY_SET_VALUE)
winreg.SetValueEx(key, "ProxyEnable", 0, winreg.REG_DWORD, 0)
winreg.CloseKey(key)

print("[OK] Proxy disabled")
print("Your internet connection is back to normal.")
