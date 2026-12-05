"""JSON-backed settings and leaderboard storage for Racer."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SETTINGS_PATH = ROOT / "settings.json"
LEADERBOARD_PATH = ROOT / "leaderboard.json"
DEFAULT_SETTINGS = {"sound": True, "car_color": "red", "difficulty": "normal"}


def _read(path, fallback):
    try:
        with path.open(encoding="utf-8") as stream:
            return json.load(stream)
    except (OSError, ValueError):
        return fallback


def load_settings():
    stored = _read(SETTINGS_PATH, {})
    settings = DEFAULT_SETTINGS | (stored if isinstance(stored, dict) else {})
    if settings["car_color"] not in ("red", "blue", "green", "yellow"):
        settings["car_color"] = "red"
    if settings["difficulty"] not in ("easy", "normal", "hard"):
        settings["difficulty"] = "normal"
    settings["sound"] = bool(settings["sound"])
    return settings


def save_settings(settings):
    SETTINGS_PATH.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")


def load_scores():
    data = _read(LEADERBOARD_PATH, [])
    return data if isinstance(data, list) else []


def add_score(entry):
    scores = load_scores()
    scores.append(entry)
    scores.sort(key=lambda row: (int(row.get("score", 0)), int(row.get("distance", 0))), reverse=True)
    scores = scores[:10]
    LEADERBOARD_PATH.write_text(json.dumps(scores, indent=2) + "\n", encoding="utf-8")
    return scores
