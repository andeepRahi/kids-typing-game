from __future__ import annotations
from datetime import datetime
from rewards.badge_manager import SessionResult
from data.storage import storage


class LeaderboardManager:
    def save(self, result: SessionResult) -> int:
        category = f"{result.language}_{result.mode}"
        entry = {
            "name":       result.profile_name,
            "wpm":        round(result.wpm, 1),
            "accuracy":   round(result.accuracy, 1),
            "date":       datetime.now().strftime("%Y-%m-%d"),
            "mode":       result.mode,
            "language":   result.language,
            "difficulty": result.difficulty,
        }
        storage.save_leaderboard_entry(category, entry)
        # return rank (1-based)
        board = storage.load_leaderboard(category)
        for i, e in enumerate(board):
            if (e["name"] == entry["name"]
                    and abs(e["wpm"] - entry["wpm"]) < 0.05):
                return i + 1
        return len(board)

    def get_board(self, language: str, mode: str) -> list[dict]:
        return storage.load_leaderboard(f"{language}_{mode}")

    def get_all(self) -> dict:
        return storage.load_all_leaderboard()


leaderboard_manager = LeaderboardManager()
