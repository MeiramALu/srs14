"""«Камера» из окна приложения O-KAM Pro на ПК: читает картинку области видео прямо с экрана.
Окно O-KAM должно быть видно целиком (не свёрнуто и не перекрыто другими окнами)."""
import ctypes, ctypes.wintypes, numpy as np, mss, cv2

ctypes.windll.user32.SetProcessDPIAware()
# область видео внутри окна (доли ширины/высоты) — по скриншоту O-KAM Pro, режим «1 окно»
X0, X1, Y0, Y1 = 0.006, 0.715, 0.165, 0.838


class WindowCam:
    def __init__(self, title="O-KAM Pro"):
        self.hwnd = ctypes.windll.user32.FindWindowW(None, title)
        if not self.hwnd:
            raise RuntimeError(f"Окно '{title}' не найдено — запустите приложение")
        self.sct = mss.mss()
        self._restore()

    def _restore(self):
        """Свёрнутое окно не рисуется — разворачиваем (SW_RESTORE)."""
        if ctypes.windll.user32.IsIconic(self.hwnd):
            ctypes.windll.user32.ShowWindow(self.hwnd, 9)
            import time; time.sleep(1)

    def _rect(self):
        r = ctypes.wintypes.RECT()
        ctypes.windll.user32.GetWindowRect(self.hwnd, ctypes.byref(r))
        w, h = r.right - r.left, r.bottom - r.top
        return {"left": int(r.left + w * X0), "top": int(r.top + h * Y0),
                "width": int(w * (X1 - X0)), "height": int(h * (Y1 - Y0))}

    def read(self):
        """PrintWindow(PW_RENDERFULLCONTENT) — работает, даже если окно перекрыто другими."""
        self._restore()
        u, g = ctypes.windll.user32, ctypes.windll.gdi32
        r = ctypes.wintypes.RECT(); u.GetWindowRect(self.hwnd, ctypes.byref(r))
        w, h = r.right - r.left, r.bottom - r.top
        hdc = u.GetWindowDC(self.hwnd); mdc = g.CreateCompatibleDC(hdc)
        bmp = g.CreateCompatibleBitmap(hdc, w, h); g.SelectObject(mdc, bmp)
        u.PrintWindow(self.hwnd, mdc, 2)
        class BIH(ctypes.Structure):
            _fields_ = [("s", ctypes.c_uint32), ("w", ctypes.c_int32), ("h", ctypes.c_int32), ("p", ctypes.c_uint16),
                        ("b", ctypes.c_uint16), ("c", ctypes.c_uint32), ("i", ctypes.c_uint32), ("x", ctypes.c_int32),
                        ("y", ctypes.c_int32), ("u", ctypes.c_uint32), ("m", ctypes.c_uint32)]
        bi = BIH(ctypes.sizeof(BIH), w, -h, 1, 32, 0)
        buf = ctypes.create_string_buffer(w * h * 4)
        g.GetDIBits(mdc, bmp, 0, h, buf, ctypes.byref(bi), 0)
        g.DeleteObject(bmp); g.DeleteDC(mdc); u.ReleaseDC(self.hwnd, hdc)
        img = np.frombuffer(buf, np.uint8).reshape(h, w, 4)[:, :, :3]
        return True, np.ascontiguousarray(img[int(h * Y0):int(h * Y1), int(w * X0):int(w * X1)])

    def release(self):
        self.sct.close()

    def isOpened(self):
        return True

