"""
ChatGPT Window Finder Test
"""
import win32gui
import win32api
import psutil

def find_chatgpt():
    # Get ChatGPT process PIDs
    chatgpt_pids = []
    for proc in psutil.process_iter(['pid', 'name']):
        if proc.info['name'] == 'ChatGPT.exe':
            chatgpt_pids.append(proc.info['pid'])
    
    print(f"Found ChatGPT PIDs: {chatgpt_pids}")
    
    # Find windows for these PIDs
    found_windows = []
    
    def enum_callback(hwnd, pids):
        if win32gui.IsWindowVisible(hwnd):
            try:
                _, pid = win32api.GetWindowThreadProcessId(hwnd)
                if pid in pids:
                    title = win32gui.GetWindowText(hwnd)
                    if title:  # Only if window has a title
                        found_windows.append((hwnd, pid, title))
                        print(f"Found window: HWND={hwnd}, PID={pid}, Title='{title}'")
            except:
                pass
        return True
    
    win32gui.EnumWindows(enum_callback, chatgpt_pids)
    
    if found_windows:
        # Use the first window with a title
        hwnd, pid, title = found_windows[0]
        print(f"\nUsing window: {title}")
        
        # Activate it
        win32gui.SetForegroundWindow(hwnd)
        print("Window activated!")
        return hwnd
    else:
        print("No ChatGPT windows found")
        return None

if __name__ == "__main__":
    find_chatgpt()
