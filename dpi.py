"""Request native-resolution Windows drawing before Tk creates its window."""
import ctypes
import sys

BASE_W, BASE_H = 520, 660

def enable_native_dpi():
    if sys.platform != "win32":
        return
    try:
        fn = ctypes.windll.user32.SetProcessDpiAwarenessContext
        fn.argtypes = [ctypes.c_void_p]
        fn.restype = ctypes.c_int
        if fn(ctypes.c_void_p(-4)):  # Per-monitor aware v2, Windows 10 1703+
            return
    except (AttributeError, OSError):
        pass
    try:
        if ctypes.windll.shcore.SetProcessDpiAwareness(1) == 0:
            return
    except (AttributeError, OSError):
        pass
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except (AttributeError, OSError):
        pass

def fit_scale(dpi, screen_w, screen_h):
    """Maintain readable dimensions, leaving space for the taskbar/titlebar."""
    return max(0.4, min(dpi / 96, (screen_w - 40) / BASE_W,
                        (screen_h - 76) / BASE_H))

def get_scale(root):
    dpi = float(root.winfo_fpixels("1i"))
    width, height = root.winfo_screenwidth(), root.winfo_screenheight()
    if sys.platform == "win32":
        try:
            from ctypes import wintypes
            user32 = ctypes.windll.user32
            fn = user32.GetDpiForWindow
            fn.argtypes = [wintypes.HWND]
            fn.restype = wintypes.UINT
            native = fn(root.winfo_id())
            if native:
                dpi = native
            rect = wintypes.RECT()
            if user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0):
                width, height = rect.right-rect.left, rect.bottom-rect.top
        except (AttributeError, OSError):
            pass
    return fit_scale(dpi, width, height)
