from __future__ import annotations
import json
import os
import pathlib
from datetime import datetime
import settings


class Storage:
    def __init__(self):
        self.base = settings.USERDATA_DIR
        self.base.mkdir(exist_ok=True)
        self._profiles_path    = self.base / "profiles.json"
        self._badges_path      = self.base / "badges.json"
        self._leaderboard_path = self.base / "leaderboard.json"

    # ── profiles ─────────────────────────────────────────────────────────────
    def load_profiles(self) -> list[dict]:
        data = self._read(self._profiles_path, {"version": 1, "profiles": []})
        return data.get("profiles", [])

    def save_profile(self, profile: dict) -> None:
        data = self._read(self._profiles_path, {"version": 1, "profiles": []})
        profiles = data.get("profiles", [])
        existing = next((p for p in profiles if p["name"] == profile["name"]), None)
        if existing:
            existing.update(profile)
        else:
            profiles.append(profile)
        data["profiles"] = profiles
        self._write(self._profiles_path, data)

    def delete_profile(self, name: str) -> None:
        data = self._read(self._profiles_path, {"version": 1, "profiles": []})
        data["profiles"] = [p for p in data.get("profiles", []) if p["name"] != name]
        self._write(self._profiles_path, data)

    # ── badges ────────────────────────────────────────────────────────────────
    def load_badges(self, profile_name: str) -> list[dict]:
        data = self._read(self._badges_path, {"version": 1})
        return data.get(profile_name, [])

    def save_badge(self, profile_name: str, badge: dict) -> None:
        data = self._read(self._badges_path, {"version": 1})
        badges = data.get(profile_name, [])
        if not any(b["badge_id"] == badge["badge_id"] for b in badges):
            badges.append(badge)
            data[profile_name] = badges
            self._write(self._badges_path, data)

    # ── leaderboard ───────────────────────────────────────────────────────────
    def load_leaderboard(self, category: str) -> list[dict]:
        data = self._read(self._leaderboard_path, {"version": 1})
        return data.get(category, [])

    def save_leaderboard_entry(self, category: str, entry: dict) -> None:
        data = self._read(self._leaderboard_path, {"version": 1})
        entries = data.get(category, [])
        entries.append(entry)
        entries.sort(key=lambda e: e.get("wpm", 0), reverse=True)
        entries = entries[:settings.LEADERBOARD_MAX]
        data[category] = entries
        self._write(self._leaderboard_path, data)

    def load_all_leaderboard(self) -> dict:
        data = self._read(self._leaderboard_path, {"version": 1})
        return {k: v for k, v in data.items() if k != "version"}

    # ── challenge pool ────────────────────────────────────────────────────────
    def load_challenge_pool(self, language: str, challenge_type: str) -> list[str]:
        path = settings.DATA_DIR / language / f"{challenge_type}.json"
        if not path.exists():
            return ["Practice typing here."]
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return ["Practice typing here."]

    # ── internal ──────────────────────────────────────────────────────────────
    def _read(self, path: pathlib.Path, default: dict) -> dict:
        if not path.exists():
            return dict(default)
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return dict(default)

    def _write(self, path: pathlib.Path, data: dict) -> None:
        tmp = path.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.flush()
            try:
                os.fsync(f.fileno())
            except Exception:
                pass
        tmp.replace(path)


storage = Storage()
