from importlib.resources import files
from pathlib import Path
from types import SimpleNamespace

import nova
import pygame

TITLE = 'TNABXPR'
SCREEN = pygame.Rect(0, 0, 640, 360)
WINDOW = pygame.Rect(0, 0, 1280, 720)
FPS = 60

VENDOR = 'dackelsoft'
APPNAME = 'tnabxpr'
STATE_DIRECTORY = Path(pygame.system.get_pref_path(VENDOR, APPNAME))
HIGHSCORE_FILE = STATE_DIRECTORY / 'highscores.json'

ASSETS = files('tnabxpr.assets')

WORLD = SCREEN.scale_by(1.25)

ROWS, COLUMNS = 22, 16
TILESIZE = 16

FULLSCREEN = False
AUDIO_ENABLE = False

STATE_SWITCH_COOLDOWN = 7.5

MOUSE_SPEED_SCALE = 0.6
PLAYER_SPEED = 100
PLAYER_INITIAL_POS = (SCREEN.centerx, 3 * (SCREEN.height / 4))
PLAYER_CATCH_RADIUS = 48
PLAYER_AIM_RADIUS = 50
AIM_PREVIEW_LENGTH = 200
AIM_PREVIEW_STEP = 8

DEFAULT_SHOOT_COOLDOWN = 0.25
BALL_NO_INITIAL = 3
BALL_SPEED_INITIAL = 250
BALL_CAPTURE_DISTANCE = TILESIZE
BALL_HEALTH_INITIAL = 10
BALL_DAMAGE_INITIAL = 10

MOB_MARCH_STEP = 8
MOB_MARCH_COOLDOWN = 5
MOB_HEALTH_INITIAL = 30
MOB_DAMAGE_INITIAL = 10
MOB_LOOT_DROP_CHANCE = 0.20
MOB_HITBOX = 7

SQUADRON_ROWS = 5
SQUARDON_COLUMNS = 10

ZE_ELASTIC_MATERIAL = nova.Material(restitution=1.0, friction=0.0)

pygame.font.init()

# basefont = ASSETS / 'fonts' / 'DSEG14Classic-Regular.ttf'
basefont = ASSETS / 'fonts' / 'Kenney Mini Square Mono.ttf'
FONTS = SimpleNamespace(
    tiny=pygame.font.Font(basefont, 6),
    small=pygame.font.Font(basefont, 8),
    normal=pygame.font.Font(basefont, 11),
    large=pygame.font.Font(basefont, 16),
    larger=pygame.font.Font(basefont, 24),
    huge=pygame.font.Font(basefont, 32),
    giant=pygame.font.Font(basefont, 64),
)

COLORS = SimpleNamespace(
    background=pygame.Color('darkslategrey'),
    default=pygame.Color('limegreen'),
    kenney_white=pygame.Color('#cfc6b8'),
    kenney_darkbrown=pygame.Color('#3e2723'),
    kenney_brown=pygame.Color('#7a444a'),
    kenney_lightbrown=pygame.Color('#bf7958'),
    kenney_orange=pygame.Color('#cfc6b8'),
    kenney_yellow=pygame.Color('#f4b41b'),
    kenney_green=pygame.Color('#38d973'),
    kenney_blue=pygame.Color('#3cacd7'),
)
