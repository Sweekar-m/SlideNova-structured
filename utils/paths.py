# utils/paths.py
import os
def default_save(folder: str, topic: str):
    base = folder or "."
    name = (topic.split()[0] if topic else "presentation") + "_SlideNova.pptx"
    return os.path.join(base, name)
