from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from typing import Callable
import settings
from data.storage import storage


@dataclass
class BadgeDef:
    badge_id: str
    label: str
    description: str
    icon_color: tuple[int, int, int]
    check: Callable[["SessionResult", list[dict]], bool]


def _wpm_check(threshold: float):
    def _check(r, _earned):
        return r.wpm >= threshold
    return _check


def _acc_check(threshold: float):
    def _check(r, _earned):
        return r.accuracy >= threshold
    return _check


def _lang_first(lang: str):
    def _check(r, earned):
        return r.language == lang and not any(
            b["badge_id"] == f"{lang}_first" for b in earned
        )
    return _check


ALL_BADGES: list[BadgeDef] = [
    BadgeDef("first_finish",   "Finisher",        "Complete your first challenge",
             (99, 102, 241),
             lambda r, e: not any(b["badge_id"] == "first_finish" for b in e)),
    BadgeDef("speed_30",       "Getting Fast",    "Reach 30 WPM",
             (52, 211, 153),   _wpm_check(30)),
    BadgeDef("speed_50",       "Speed Demon",     "Reach 50 WPM",
             (251, 191, 36),   _wpm_check(50)),
    BadgeDef("speed_80",       "Keyboard Ninja",  "Reach 80 WPM",
             (249, 115, 22),   _wpm_check(80)),
    BadgeDef("speed_100",      "Century Club",    "Reach 100 WPM",
             (244, 63,  123),  _wpm_check(100)),
    BadgeDef("accuracy_95",    "Sharp Shooter",   "95%+ accuracy",
             (0,   200, 255),  _acc_check(95)),
    BadgeDef("accuracy_100",   "Perfectionist",   "100% accuracy",
             (234, 179,   8),  _acc_check(100)),
    BadgeDef("nepali_first",   "Namaste",         "Complete a Nepali challenge",
             (138, 201,  38),  _lang_first(settings.LANG_NEPALI)),
    BadgeDef("numsym_first",   "Number Cruncher", "Complete a Numbers challenge",
             (162,  86, 175),  _lang_first(settings.LANG_NUMSYM)),
    BadgeDef("speed_child_20", "Young Typer",     "Reach 20 WPM (children mode)",
             (255, 129,  74),
             lambda r, e: r.difficulty == settings.DIFFICULTY_CHILDREN
                          and r.wpm >= 20
                          and not any(b["badge_id"] == "speed_child_20" for b in e)),
]

BADGE_BY_ID = {b.badge_id: b for b in ALL_BADGES}


@dataclass
class SessionResult:
    wpm: float
    accuracy: float
    language: str
    mode: str
    difficulty: str
    profile_name: str
    duration_sec: float = 0.0


class BadgeManager:
    def check_and_award(self, result: SessionResult) -> list[BadgeDef]:
        earned_records = storage.load_badges(result.profile_name)
        newly_earned: list[BadgeDef] = []
        for badge in ALL_BADGES:
            if any(b["badge_id"] == badge.badge_id for b in earned_records):
                continue
            try:
                if badge.check(result, earned_records):
                    record = {
                        "badge_id":    badge.badge_id,
                        "label":       badge.label,
                        "description": badge.description,
                        "earned_at":   datetime.now().isoformat(),
                        "wpm":         result.wpm,
                        "language":    result.language,
                        "mode":        result.mode,
                    }
                    storage.save_badge(result.profile_name, record)
                    newly_earned.append(badge)
                    earned_records.append(record)
            except Exception:
                pass
        return newly_earned


badge_manager = BadgeManager()
