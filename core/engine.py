import ctypes
from pathlib import Path
import re

class CivicEngine:
    def __init__(self):
        self.lib = None
        dll = Path(__file__).resolve().parents[1] / "c_engine" / "civic_engine.dll"
        if dll.exists():
            try:
                self.lib = ctypes.CDLL(str(dll))
                self.lib.civic_priority.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int]
                self.lib.civic_priority.restype = ctypes.c_int
                self.lib.civic_similarity.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
                self.lib.civic_similarity.restype = ctypes.c_int
            except (OSError, AttributeError):
                self.lib = None

    def priority(self, category, text, repeat_count=0):
        if self.lib:
            return max(0, min(100, int(self.lib.civic_priority(
                self._category_code(category), text.encode("utf-8"), min(repeat_count, 25)))))
        # Python fallback keeps the MVP usable before the optional C DLL is compiled.
        urgency = ["flooding", "danger", "sparking", "fire", "collapse", "accident"]
        category_points = {"Drainage": 20, "Road": 15, "Water": 12, "Streetlight": 12, "Garbage": 8}.get(category, 5)
        urgency_points = min(25, sum(5 for w in urgency if w in text.lower()))
        repeat_points = min(25, repeat_count)
        return min(100, category_points + urgency_points + repeat_points + 10)

    def similarity(self, a, b):
        if self.lib:
            return int(self.lib.civic_similarity(a.encode("utf-8"), b.encode("utf-8")))
        wa, wb = self._tokens(a), self._tokens(b)
        if not wa or not wb: return 0
        return int(100 * len(wa & wb) / len(wa | wb))

    @staticmethod
    def _tokens(text):
        return {w for w in re.findall(r"[a-z0-9]+", (text or "").lower()) if len(w) > 2
                and w not in {"the","and","near","with","for","from","that","this"}}

    @staticmethod
    def _category_code(category):
        return {"Road":1, "Garbage":2, "Streetlight":3, "Water":4, "Drainage":5}.get(category, 0)
