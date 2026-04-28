from __future__ import annotations
import time
import unicodedata

# Longest-match-first transliteration map (romanised → Devanagari)
_MAP: list[tuple[str, str]] = [
    # digraphs first
    ("kh", "\u0916"), ("gh", "\u0918"), ("ch", "\u091B"),
    ("jh", "\u091D"), ("th", "\u0925"), ("dh", "\u0927"),
    ("ph", "\u092B"), ("bh", "\u092D"), ("sh", "\u0936"),
    ("ng", "\u0919"), ("ny", "\u091E"),
    # consonants
    ("k",  "\u0915"), ("g",  "\u0917"), ("c",  "\u091A"),
    ("j",  "\u091C"), ("t",  "\u0924"), ("d",  "\u0926"),
    ("n",  "\u0928"), ("p",  "\u092A"), ("b",  "\u092C"),
    ("m",  "\u092E"), ("y",  "\u092F"), ("r",  "\u0930"),
    ("l",  "\u0932"), ("v",  "\u0935"), ("w",  "\u0935"),
    ("s",  "\u0938"), ("h",  "\u0939"),
    # vowels
    ("aa", "\u0906"), ("ii", "\u0908"), ("uu", "\u090A"),
    ("ai", "\u0910"), ("au", "\u0914"), ("ee", "\u0908"),
    ("oo", "\u090A"),
    ("a",  "\u0905"), ("i",  "\u0907"), ("u",  "\u0909"),
    ("e",  "\u090F"), ("o",  "\u0913"),
]

BUFFER_TIMEOUT = 0.15   # seconds


class NepaliInputHandler:
    def __init__(self):
        self._buf = ""
        self._last_time = 0.0

    def process_key(self, key_char: str) -> str:
        now = time.monotonic()
        if now - self._last_time > BUFFER_TIMEOUT and self._buf:
            self._buf = ""
        self._last_time = now
        self._buf += key_char.lower()

        # try longest match
        for latin, devanagari in _MAP:
            if self._buf.endswith(latin):
                self._buf = ""
                return devanagari
        # if buffer is 2+ chars and no match, flush first char as-is
        if len(self._buf) >= 2:
            out = self._buf[0]
            self._buf = self._buf[1:]
            return out
        return ""

    def flush(self) -> str:
        out = self._buf
        self._buf = ""
        return out

    def reset(self) -> None:
        self._buf = ""


def smart_backspace(text: str) -> str:
    if not text:
        return text
    if unicodedata.combining(text[-1]):
        return text[:-2] if len(text) >= 2 else ""
    return text[:-1]
