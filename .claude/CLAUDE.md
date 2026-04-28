# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the App

```bash
# Activate virtual environment (Windows)
venv\Scripts\activate

# Run the app
python main.py
```

## Dependencies

```bash
pip install -r requirements.txt   # pygame>=2.5
```

## Architecture Overview

Typeshala is a PyGame-based typing practice application. The entry point is `main.py`, which instantiates `AppController` (`core/app_controller.py`) — it owns the PyGame window, clock, and the main game loop.

### Core Systems (`core/`)

- **`AppController`** — bootstraps PyGame, holds `SceneManager`, `EventBus`, and `current_profile`. The game loop delegates `handle_event`, `update`, and `draw` to the active scene each frame (60 FPS).
- **`SceneManager`** — stack-based scene routing. Use `push` to overlay a new scene (e.g., results over practice), `pop` to return, `replace` for in-place navigation, and `clear_and_push` for root-level transitions. Includes a short fade-out animation.
- **`EventBus`** — simple pub/sub for decoupled communication (`subscribe`, `unsubscribe`, `emit`).

### Scenes (`scenes/`)

All scenes extend `BaseScene`, which defines the lifecycle: `on_enter`, `on_exit`, `on_resume`, `handle_event(event)`, `update(dt)`, `draw(surface)`.

Scene flow: `SplashScene` → `ProfileScene` → `MainMenuScene` → `PracticeScene` / `TimedScene` / `CustomTextScene` → `ResultsScene` → `LeaderboardScene`.

### Engine (`engine/`)

- **`TypingEngine`** — pure logic: takes `(typed, target)` strings, returns a `TypingState` with per-character `CharState` (PENDING/CORRECT/WRONG) and `is_complete`. NFC-normalizes both strings for Unicode safety.
- **`WPMCalculator`** — tracks keypress timing to produce live and final WPM and accuracy.
- **`ChallengeLoader`** — loads challenge text from `data/<language>/<mode>.json` via `Storage`, applies difficulty filtering (word length, count), and returns a single challenge string.
- **`NepaliInputHandler`** — buffer-based romanisation-to-Devanagari transliteration (e.g. `"kh"` → `"ख"`). `smart_backspace` handles combining characters correctly.

### Data & Storage (`data/`)

- **`Storage`** (`data/storage.py`) — single singleton `storage`. Reads/writes JSON files under `userdata/` using atomic `tmp → replace` writes. Manages `profiles.json`, `badges.json`, and `leaderboard.json`.
- Challenge pools live in `data/<language>/<mode>.json` (e.g. `data/english/words.json`). Supported languages: `english`, `nepali`, `numbers_symbols`. Supported modes: `words`, `sentences`, `paragraphs`.

### Rewards (`rewards/`)

- **`BadgeManager`** — evaluates `SessionResult` against `ALL_BADGES` definitions after each session and persists newly earned badges.
- **`LeaderboardManager`** — saves session WPM to the leaderboard, keyed by `language+mode+difficulty` category, capped at `LEADERBOARD_MAX` (20).
- **`SoundManager`** — plays `correct`, `wrong`, and `complete` sounds via `pygame.mixer`.
- **`Confetti`** — particle effect drawn on results screen.

### Components (`components/`)

Reusable PyGame widgets: `Button`, `TextDisplay` (renders per-character colour states), `TextInput` (handles `KEYDOWN`/`TEXTINPUT` events, routes through `NepaliInputHandler` for Nepali), `WPMMeter`, `TimerBar`, `BadgeCard`, `ScrollableList`.

### Settings (`settings.py`)

Global constants: screen dimensions, colour palette, font paths (Windows system fonts — `Nirmala.ttc` for Nepali/Devanagari, Arial for Latin), difficulty profiles, language/mode constants. `get_font(size, bold, nepali)` loads the correct font lazily after `pygame.init()`.

### Persistent Data (`userdata/`)

JSON files written by `Storage`. Not committed — generated at runtime.

## Key Design Patterns

- **Difficulty profiles** (`engine/challenge_loader.py:DIFFICULTY_PROFILES`) control font sizes, word-length limits, time limits, and badge multipliers — add new difficulties here.
- **Badge definitions** (`rewards/badge_manager.py:ALL_BADGES`) are data-driven: each `BadgeDef` carries a `check(result, earned_so_far) -> bool` callable.
- Scenes create all their UI components in `__init__`, not `on_enter`. `on_enter` / `on_resume` reset runtime state and activate inputs.
- `AppController.current_profile` is the single source of truth for the logged-in profile dict; scenes read and mutate it directly, then call `storage.save_profile`.
