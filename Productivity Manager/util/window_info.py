



# Source - https://stackoverflow.com/a/58355052
# Posted by Mitch McMabers, modified by community. See post 'Timeline' for change history
# Retrieved 2026-12-30, License - CC BY-SA 4.0

from typing import Optional
import ctypes
from ctypes import wintypes, windll, create_unicode_buffer

# def getForegroundWindowTitle() -> Optional[str]:
#     hWnd = windll.user32.GetForegroundWindow()
#     length = windll.user32.GetWindowTextLengthW(hWnd)
#     buf = create_unicode_buffer(length + 1)
#     windll.user32.GetWindowTextW(hWnd, buf, length + 1)
    
#     # 1-liner alternative: return buf.value if buf.value else None
#     if buf.value:
#         return buf.value
#     else:
#         return None

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

def getForegroundWindow(): # CHATGPT CODED

    # Get foreground window handle
    hwnd = user32.GetForegroundWindow()

    if not hwnd:
        return None

    # Get window title
    length = user32.GetWindowTextLengthW(hwnd)
    buffer = create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buffer, length + 1)
    window_title = buffer.value or None

    # Get process ID
    pid = wintypes.DWORD()

    user32.GetWindowThreadProcessId(
        hwnd,
        ctypes.byref(pid)
    )

    # Get process name
    PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
    process_handle = kernel32.OpenProcess(
        PROCESS_QUERY_LIMITED_INFORMATION,
        False,
        pid.value
    )

    process_name = None

    if process_handle:
        try:
            size = wintypes.DWORD(260)
            exe_buffer = create_unicode_buffer(size.value)

            if kernel32.QueryFullProcessImageNameW(
                process_handle,
                0,
                exe_buffer,
                ctypes.byref(size)
            ):
                process_name = exe_buffer.value.split("\\")[-1]
        finally:
            kernel32.CloseHandle(process_handle)
    return {
        "window_title": window_title,
        "process_name": process_name
    }


# import time

# time.sleep(2)

# print(getForegroundWindow())



