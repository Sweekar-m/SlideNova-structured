# core/templates.py
import os

class TemplateCatalog:
    """
    Map template friendly names to asset image paths and theme hints.
    resource_base should point to assets folder containing temp1,temp2...
    """
    def __init__(self, resource_base: str):
        self.base = resource_base
        # Map name -> (preview_image, bg_image_for_slides, is_dark)
        self.map = {
            "Deep Twilight": ("temp1/temp1.png","temp1/temp1.png" , True),
            "Deep Charcoal": ("temp1/temp2.png", "temp1/temp2.png", True),
            "Sunset Glow": ("temp1/temp3.png", "temp1/temp3.png", False),
            "Deep Haze": ("temp2/temp2_1.png", "temp2/nxt.png", True),
            "Cyber Nexus": ("temp2/temp2_2.png", "temp2/temp2_2.png", True),
            "Deep Sync": ("temp2/temp2_3.png", "temp2/nex2.png", True),
            "Aqua Flow": ("temp3/temp3_1.jpg", "temp3/temp3_1.jpg", False),
            "Crystal Edge": ("temp3/temp3_2.jpg", "temp3/temp3_2.jpg", False),
            "Polygonal Ice": ("temp3/temp3_3.jpg", "temp3/temp3_3.jpg", False),
            "Business Glow": ("temp4/temp4_1.jpg", "temp4/temp4_1.jpg", False),
            "Digital Frame": ("temp4/temp4_2.jpg", "temp4/nxt.jpg", True),
            "Sleek Design": ("temp4/temp4_3.jpg", "temp4/temp4_3.jpg", False),
        }

    def _abs(self, rel):
        if not rel:
            return None
        p = os.path.join(self.base, rel)
        return p if os.path.exists(p) else None

    def list_template_names(self):
        return list(self.map.keys())

    def get_preview_image(self, name):
        rel = self.map.get(name, (None, None, None))[0]
        return self._abs(rel)

    def resolve_template(self, name):
        preview, bg, is_dark = self.map.get(name, (None, None, False))
        return {"preview": self._abs(preview), "bg": self._abs(bg), "is_dark": bool(is_dark)}
