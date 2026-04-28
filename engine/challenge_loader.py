from __future__ import annotations
import random
from dataclasses import dataclass
import settings
from data.storage import storage


@dataclass
class DifficultyProfile:
    label: str
    font_size_target: int
    font_size_input: int
    max_word_len: int        # 0 = no limit
    time_limit_sec: int
    wpm_badge_mult: float
    show_hints: bool


DIFFICULTY_PROFILES = {
    settings.DIFFICULTY_CHILDREN: DifficultyProfile(
        label="Children",
        font_size_target=30,
        font_size_input=26,
        max_word_len=6,
        time_limit_sec=120,
        wpm_badge_mult=1.0,
        show_hints=True,
    ),
}


class ChallengeLoader:
    def get(
        self,
        language: str,
        mode: str,
        difficulty: str,
        custom_text: str = "",
    ) -> str:
        if mode == settings.MODE_CUSTOM:
            return custom_text.strip() if custom_text.strip() else "Type your custom text here."

        pool = storage.load_challenge_pool(language, mode)
        if not pool:
            return "Practice typing here."

        profile = DIFFICULTY_PROFILES[settings.DIFFICULTY_CHILDREN]

        if mode == settings.MODE_WORDS:
            if profile.max_word_len > 0:
                pool = [w for w in pool if len(w) <= profile.max_word_len] or pool
            words = random.sample(pool, min(10, len(pool)))
            return " ".join(words)

        return random.choice(pool)


challenge_loader = ChallengeLoader()
