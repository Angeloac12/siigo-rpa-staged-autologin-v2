import time, functools, traceback
from pathlib import Path
def ensure_dirs(paths):
    for p in paths:
        Path(p).mkdir(parents=True, exist_ok=True)
def log(msg):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {msg}")
def screenshot_on_error(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        ui = args[0]
        page = getattr(ui, "page", None)
        try:
            return fn(*args, **kwargs)
        except Exception as e:
            try:
                if page:
                    fname = f"./logs/err_{int(time.time())}.png"
                    page.screenshot(path=fname, full_page=True)
                    log(f"Screenshot de error: {fname}")
            except: pass
            traceback.print_exc()
            raise
    return wrapper
