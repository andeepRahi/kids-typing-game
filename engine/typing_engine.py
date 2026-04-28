from __future__ import annotations
import unicodedata
from dataclasses import dataclass, field
from enum import Enum


class CharState(Enum):
    PENDING = 0
    CORRECT = 1
    WRONG   = 2


@dataclass
class TypingState:
    target: str
    typed: str
    char_states: list[CharState]
    cursor_pos: int
    error_count: int
    is_complete: bool


class TypingEngine:
    @staticmethod
    def normalize(text: str) -> str:
        return unicodedata.normalize("NFC", text)

    def process_input(self, typed: str, target: str) -> TypingState:
        typed  = self.normalize(typed)
        target = self.normalize(target)

        states: list[CharState] = []
        errors = 0
        for i, ch in enumerate(target):
            if i < len(typed):
                if typed[i] == ch:
                    states.append(CharState.CORRECT)
                else:
                    states.append(CharState.WRONG)
                    errors += 1
            else:
                states.append(CharState.PENDING)

        cursor_pos = min(len(typed), len(target))
        is_complete = (
            len(typed) >= len(target)
            and all(s == CharState.CORRECT for s in states)
        )

        return TypingState(
            target=target,
            typed=typed,
            char_states=states,
            cursor_pos=cursor_pos,
            error_count=errors,
            is_complete=is_complete,
        )
