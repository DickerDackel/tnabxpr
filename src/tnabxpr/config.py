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
)

WALLS = {
    'nw': '18',
    'n':  '19',
    'ne': '20',
    'w':  '50',
    'e':  '52',
    'sw': '82',
    's':  '83',
    'se': '84',

}

MOBS_1BIT = [
    '24', '25', '26', '27', '28', '29', '30', '31', '56', '57', '58', '59',
    '60', '61', '62', '63', '88', '89', '91', '92', '93', '94', '95', '120',
    '121', '122', '123', '124', '125', '126', '127', '152', '153', '154',
    '155', '156', '157', '158', '159', '184', '185', '186', '187', '188',
    '189', '191', '216', '217', '218', '219', '220', '221', '222', '223',
    '248', '249', '250', '251', '252', '253', '254', '255', '280', '281',
    '282', '283', '284', '285', '286', '287', '312', '313', '314', '315',
    '316', '317', '318', '319'
]

BLAST_SPRITES = ['755', '756', '757']

CURSORS_1BIT = ['467', '468', '469', '470', '471', '472', '473', '474', '475', '476', '477', '478', '479']

DEFAULT_CURSOR = 1

BALLS_1BIT = ['773', '774', '775', '776']

CARDS = [
    '532', '533', '534', '535', '536', '537', '538', '539', '540', '541', '542', '543',
    '564', '565', '566', '567', '568', '569', '570', '571', '572', '573', '574', '575',
    '596', '597', '598', '599', '600', '601', '602', '603', '604', '605', '606', '607',
    '628', '629', '630', '631', '632', '633', '634', '635', '636', '637', '638', '639'
]

BONUS_DROPS = {
    'armor': [
        '704', '705', '706', '707', '708', '709', '710', '711', '712', '713',
        '714', '736', '737', '738', '739', '740', '741', '742', '743', '744',
        '745', '746', '805', '806', '807', '808', '837', '838', '839', '840'
    ],
    'player-powerups': [
        '768', '769', '770', '771', '772', '800', '801', '802', '803', '804',
        '832', '833', '834', '835', '836', '864', '865', '866', '867', '868',
        '896', '897', '898', '899', '900', '928', '929', '930', '931', '932',
        '960', '961', '962', '963', '964', '992', '993', '994', '995', '996'
    ],
    'ball-powerups': [
        '869', '870', '871', '872', '873', '901', '902', '903', '904', '905',
        '906', '933', '934', '935', '936', '937', '938', '965', '966', '967',
        '968', '969', '970', '997', '998', '999', '1000', '1001', '1002',
        '1003'
    ],
    'score': [
        '150', '151', '179', '180', '720', '721', '722', '779', '780', '809',
        '841', '842', '843', '844', '845', '846', '847', '917'
    ],
    'poison': [
        '417', '448', '449', '450', '480', '481', '758', '784', '785', '786'
    ],
    'health': [
        '727', '728', '729', '730', '816', '817', '818', '848', '849', '850',
        '912', '913', '914', '944', '945'
    ],

}

MARCHING_SOUNDS = [
    'marching-001', 'marching-002', 'marching-003', 'marching-004', 'marching-005', 'marching-006',
    'marching-007', 'marching-008', 'marching-009', 'marching-010', 'marching-011', 'marching-012',
    'marching-013', 'marching-014', 'marching-015', 'marching-016', 'marching-017', 'marching-018',
    'marching-019', 'marching-020', 'marching-021', 'marching-022', 'marching-023', 'marching-024',
    'marching-025', 'marching-026', 'marching-027', 'marching-028', 'marching-029', 'marching-030',
]

AIM_CURSORS = {
    'full': ['663', '664', '665', '666'],
    'open': ['695', '696', '697', '698']
}
