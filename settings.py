import pathlib
import pygame

BASE_DIR = pathlib.Path(__file__).parent
USERDATA_DIR = BASE_DIR / "userdata"
DATA_DIR = BASE_DIR / "data"

# Screen
SCREEN_W = 1100
SCREEN_H = 700
FPS = 60
TITLE = "Typeshala - Type & Grow"

# Colours — bright cartoon palette
BG_DARK       = (80,  40, 220)    # used as fallback / solid fill
BG_PANEL      = (255, 255, 255)   # white cards on gradient
BG_INPUT      = (230, 235, 255)   # very light lavender input
ACCENT        = (100,  60, 255)   # vivid violet
ACCENT_LIGHT  = (150, 130, 255)
SUCCESS       = (20,  200,  90)   # neon green
ERROR         = (230,  40,  70)   # vivid red
PENDING       = (80,   80, 130)   # muted blue-gray for dark text on light bg
WHITE         = (255, 255, 255)
BLACK         = (10,  10,  30)    # near-black for text on light panels
YELLOW        = (255, 190,   0)   # bright gold-yellow
ORANGE        = (255, 120,  10)   # vivid orange
PINK          = (240,  30, 140)   # hot pink
PURPLE        = (170,  40, 240)   # bright purple
GOLD          = (220, 165,   0)   # gold
TEAL          = (0,   200, 185)   # cartoon teal
LIME          = (110, 220,  30)   # lime green

# Gradient background colours (top → bottom) — warm candy palette for kids
GRAD_TOP = (255, 100, 160)   # coral-pink
GRAD_BOT = (60,  190, 255)   # sky blue

# Cached gradient surface — rebuilt whenever the window size changes
_bg_cache: "pygame.Surface | None" = None


def draw_gradient_bg(surface: "pygame.Surface") -> None:
    """Blit a vivid purple→sky-blue gradient onto *surface* (cached for speed)."""
    global _bg_cache
    size = surface.get_size()
    if _bg_cache is None or _bg_cache.get_size() != size:
        _bg_cache = pygame.Surface(size)
        w, h = size
        for y in range(h):
            t = y / max(1, h - 1)
            color = (
                int(GRAD_TOP[0] + (GRAD_BOT[0] - GRAD_TOP[0]) * t),
                int(GRAD_TOP[1] + (GRAD_BOT[1] - GRAD_TOP[1]) * t),
                int(GRAD_TOP[2] + (GRAD_BOT[2] - GRAD_TOP[2]) * t),
            )
            pygame.draw.line(_bg_cache, color, (0, y), (w, y))
    surface.blit(_bg_cache, (0, 0))

# Child mode palette (brighter)
CHILD_BG      = (10,  20,  60)
CHILD_ACCENT  = (0,   200, 255)

# Fonts — loaded lazily after pygame.init()
FONT_PATH_NIRMALA = "C:/Windows/Fonts/Nirmala.ttc"
FONT_PATH_BOLD    = "C:/Windows/Fonts/arialbd.ttf"
FONT_PATH_REGULAR = "C:/Windows/Fonts/arial.ttf"

# Difficulty
DIFFICULTY_CHILDREN = "children"

# Languages
LANG_ENGLISH  = "english"
LANG_NEPALI   = "nepali"
LANG_NUMSYM   = "numbers_symbols"

# Challenge types
MODE_WORDS      = "words"
MODE_SENTENCES  = "sentences"
MODE_PARAGRAPHS = "paragraphs"
MODE_TIMED      = "timed"
MODE_CUSTOM     = "custom"

TIMED_DURATION = 60   # seconds

# Leaderboard
LEADERBOARD_MAX = 20

def get_font(size: int, bold: bool = False, nepali: bool = False) -> pygame.font.Font:
    if nepali:
        try:
            return pygame.font.Font(FONT_PATH_NIRMALA, size)
        except Exception:
            return pygame.font.SysFont("Arial", size)
    path = FONT_PATH_BOLD if bold else FONT_PATH_REGULAR
    try:
        return pygame.font.Font(path, size)
    except Exception:
        return pygame.font.SysFont("Arial", size, bold=bold)
