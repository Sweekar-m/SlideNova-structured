# utils/resource.py
import sys, os
def resource_path(relative_path: str) -> str:
    try:
        base = sys._MEIPASS
    except Exception:
        base = os.path.abspath(os.path.dirname(__file__) + "/..")
    return os.path.join(base, relative_path)
