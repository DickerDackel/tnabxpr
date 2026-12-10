from enum import IntEnum, StrEnum, auto
from typing import Sequence, TypeAlias

import pygame
import glm

Vector: TypeAlias = (pygame.Vector2 | glm.vec2 | Sequence[float])


class ECSDomains(StrEnum):
    GLOBAL = auto()
    TIME_BASED = auto()
    DYNAMICS_MUTATORS = auto()
    AIMING = auto()
    TRACKING = auto()
    MOMENTUM_MUTATORS = auto()
    LIFECYCLE = auto()


class Entity(StrEnum):
    AIM = auto()
    CARDSTACK = auto()
    CROSSHAIR = auto()
    PAUSE = auto()
    PLAYER = auto()


class SpriteLayer(IntEnum):
    BACKGROUND = auto()
    FX_BACKGROUND = auto()
    GROUND = auto()
    FX_GROUND = auto()
    DEBRIS = auto()
    ENEMIES = auto()
    PLAYER = auto()
    FX_ACTORS = auto()
    LOOT = auto()
    BULLETS = auto()
    FX_TOP = auto()
    HUD = auto()
    FX_HUD = auto()


class NovaCollisionGroup(IntEnum):
    OBSTACLES     = 0b00000000_00000001
    CARDSTACK     = 0b00000000_00000010
    PLAYER        = 0b00000000_00000100
    BALLS         = 0b00000000_00001000
    ENEMIES       = 0b00000000_00010000
    ENEMY_BULLETS = 0b00000000_00100000
    LOOT          = 0b00000000_01000000
    UPGRADES      = 0b00000000_10000000
    PASSTHROUGH   = 0b00000001_00000000
