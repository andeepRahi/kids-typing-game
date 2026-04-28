from __future__ import annotations
import time
from collections import deque


class WPMCalculator:
    WORD_SIZE = 5
    ROLLING_WINDOW = 10.0   # seconds for live WPM

    def __init__(self):
        self._start_time: float | None = None
        self._correct_chars = 0
        self._total_chars   = 0
        self._timestamps: deque[float] = deque()

    def start(self) -> None:
        self._start_time  = time.monotonic()
        self._correct_chars = 0
        self._total_chars   = 0
        self._timestamps.clear()

    def record_keypress(self, correct: bool) -> None:
        now = time.monotonic()
        if self._start_time is None:
            self._start_time = now
        self._total_chars += 1
        if correct:
            self._correct_chars += 1
            self._timestamps.append(now)

    def get_wpm(self) -> float:
        if self._start_time is None:
            return 0.0
        now = time.monotonic()
        # prune old timestamps outside rolling window
        cutoff = now - self.ROLLING_WINDOW
        while self._timestamps and self._timestamps[0] < cutoff:
            self._timestamps.popleft()
        if len(self._timestamps) < 2:
            # fall back to overall WPM
            elapsed = max(now - self._start_time, 0.5)
            return (self._correct_chars / self.WORD_SIZE) / (elapsed / 60.0)
        window = now - self._timestamps[0]
        if window < 0.1:
            return 0.0
        return (len(self._timestamps) / self.WORD_SIZE) / (window / 60.0)

    def get_final_wpm(self) -> float:
        if self._start_time is None:
            return 0.0
        elapsed = max(time.monotonic() - self._start_time, 0.5)
        return (self._correct_chars / self.WORD_SIZE) / (elapsed / 60.0)

    def get_accuracy(self) -> float:
        if self._total_chars == 0:
            return 100.0
        return round(self._correct_chars / self._total_chars * 100, 1)

    def get_elapsed(self) -> float:
        if self._start_time is None:
            return 0.0
        return time.monotonic() - self._start_time

    def reset(self) -> None:
        self._start_time    = None
        self._correct_chars = 0
        self._total_chars   = 0
        self._timestamps.clear()
