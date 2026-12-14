from random import choice, randint, random
from pprint import pprint

import glm
import nova
import patternengine as pe
import pygame._sdl2 as sdl2
import tinyecs as ecs
import tinyecs.compsys as cs

from aenum import extend_enum
from ddframework.cache import cache as CACHE
from ddframework.soundpool import play_sound
from glm import vec2
from pgcooldown import Cooldown, LerpThing, LTRepeat
from rpeasings import easings

import tnabxpr.compsys as tcs
import tnabxpr.config as C
import tnabxpr.globals as G

from tnabxpr.novahelpers import nova_update_collision_filter, remove_entity_from_nova
from tnabxpr.utils import random_vector, sprite_from_text

from tnabxpr.types import Entity, NovaCollisionGroup, SpriteLayer


def mk_base_sprite(spritesheet, name, pos, *, eid=None, **kwargs):
    """Create an entity with a sprite and a prsa.

    :param spritesheet: The spritesheet to take the sprite from
    :param name: The specific entry of the given spritesheet
    :param pos: Coordinates to place the PRSA
    :param eid: Optional entity ID instead of a random uuid4

    Adds:
        - cs.Comp.SPRITE
        - cs.Comp.PRSA
    """

    prsa = cs.PRSA(pos=vec2(pos))

    texture = CACHE['texture'][spritesheet]
    srcrect = CACHE['atlas'][spritesheet][name]

    sprite = cs.TSprite(texture, srcrect, **kwargs)

    eid = ecs.create_entity(eid) if eid is not None else ecs.create_entity()

    eid = ecs.create_entity(eid)
    ecs.add_component(eid, cs.Comp.SPRITE, sprite)
    ecs.add_component(eid, cs.Comp.PRSA, prsa)

    return eid


# FIXME, outdated
# def mk_aim(parent, target, eid=None):
#     pos = vec2(-100, -100)
#     orbit = tcs.OrbitAim(anchor=Entity.PLAYER, target=Entity.CROSSHAIR, radius=C.PLAYER_AIM_RADIUS)
#
#     eid = mk_base_sprite('tileset_legacy', C.AIM_CURSORS['full'][1], pos, layer=SpriteLayer.HUD, eid=Entity.AIM)
#     ecs.add_component(eid, cs.Comp.ORBIT_AIM, orbit)


def mk_ball(pos, momentum, category=NovaCollisionGroup.BALLS, ball_idx=0, eid=None) -> ecs.EntityID:
    """Create a ball.

    :param pos: Start position of the new ball
    :param momentum: The momentum of the ball
    :param category: The Nova collision group
    :param ball_idx: Alternative sprite
    :param eid: A fixed entity ID instead of the random uuid4

    `ball_idx` is an index into `tnabxpr.config.BALLS_1BIT list

    Adds:
        - cs.Comp.SPRITE
        - cs.Comp.PRSA
        - cs.Comp.IS_BALL
        - cs.Comp.FOLLOWUP
        - cs.Comp.HEALTH
        - cs.Comp.DAMAGE
        - cs.Comp.PRSA_FROM_NOVA
        - cs.Comp.NOVA_BODY
        - cs.Comp.LIFETIME

    """

    space = G.space
    body = nova.RigidBody(type=nova.RigidBodyType.DYNAMIC,
                          material=C.ZE_ELASTIC_MATERIAL,
                          position=nova.Vector2(*pos))
    shape = nova.ShapeFactory.circle(4)
    body.add_shape(shape)
    body.linear_velocity = nova.Vector2(*momentum)
    nova_update_collision_filter(body, category=category,
                                 mask=(NovaCollisionGroup.ENEMIES
                                       | NovaCollisionGroup.OBSTACLES))
    space.add_rigidbody(body)

    lifetime = Cooldown(5)

    eid = mk_base_sprite('tileset_legacy', CACHE['collection']['balls'][ball_idx], pos, eid=eid, layer=SpriteLayer.BULLETS, scale=0.5)
    ecs.add_component(eid, cs.Comp.IS_BALL, True)
    ecs.add_component(eid, cs.Comp.FOLLOWUP, remove_entity_from_nova)
    ecs.add_component(eid, cs.Comp.HEALTH, C.BALL_HEALTH_INITIAL)
    ecs.add_component(eid, cs.Comp.DAMAGE, C.BALL_DAMAGE_INITIAL)
    ecs.add_component(eid, cs.Comp.PRSA_FROM_NOVA, True)
    ecs.add_component(eid, cs.Comp.NOVA_BODY, body)
    ecs.add_component(eid, cs.Comp.LIFETIME, lifetime)

    return eid


def mk_passthrough_ball(pos, momentum, eid=None) -> ecs.EntityID:
    """Create a non-colliding ball.

    :param pos: Start position of the new ball
    :param momentum: The momentum of the ball

    Calls `tnabxpr.launchers.mk_ball` with a collison group that has the PASSTHROUGH bit set.
    """

    category = NovaCollisionGroup.BALLS | NovaCollisionGroup.PASSTHROUGH
    return mk_ball(pos, momentum, category=category, ball_idx=1, eid=eid)


def mk_ball_slot(pos):
    """Create a ball slot in the gui.

    :param pos: The screen position.

    Runs `tnabxpr.launchers.mk_base_sprite`.
    """

    return mk_base_sprite('tileset_legacy', CACHE['collection']['balls'][0], pos, layer=SpriteLayer.HUD, scale=0.5)


def mk_blast(pos,
             duration,
             shapes,
             layer=0,
             shards_min=3, shards_max=5,
             r_min=8, r_max=16,
             scale_t0=0.25, scale_t1=1,
             alpha_t0=255, alpha_t1=0,
             ease='out_quint'):
    """Create a ball.

    :param pos: Start position of the new ball
    :param duration: Diration of the blast animation
    :param shapes: List of shapes to chose from for the particles
    :param layer: The sprite layer e.g. SpriteLayer.FX_GROUND
    :param shards_min: Minumum number of shards
    :param shards_min: Maximum number of shards
    :param r_min: Minumum radius particles drift
    :param r_max: Maximum radius particles drift
    :param scale_t0: Sprite scale at start
    :param scale_t1: Sprite scale at end
    :param alpha_t0: Sprite alpha at start
    :param alpha_t1: Sprite alpha at end
    :param ease: Easing function for drift, scale and alpha lerps

    Adds:
        - cs.Comp.SPRITE
        - cs.Comp.PRSA
        - cs.Comp.LIFETIME
        - cs.Comp.LERP_ALPHA
        - cs.Comp.LERP_SCALE
        - cs.Comp.LERP_POSITION
    """

    for i in range(randint(shards_min, shards_max)):
        lifetime = Cooldown(duration)
        lerp_alpha = LerpThing(alpha_t0, alpha_t1, duration, ease=easings[ease], repeat=LTRepeat.OFF)
        lerp_scale = LerpThing(scale_t0, scale_t1, duration, ease=easings[ease], repeat=LTRepeat.OFF)

        direction = glm.rotate(vec2(1, 0), glm.two_pi() * random())
        distance = r_min + (r_max - r_min) * random()
        dest = LerpThing(r_min, distance, duration, ease=easings[ease], repeat=LTRepeat.OFF)
        lerp_pos = cs.LerpPosition(vec2(pos), direction, dest)

        shrapnel = choice(shapes)

        eid = mk_base_sprite('tileset_legacy', shrapnel, pos, layer=layer)
        ecs.add_component(eid, cs.Comp.LIFETIME, lifetime)
        ecs.add_component(eid, cs.Comp.LERP_ALPHA, lerp_alpha)
        ecs.add_component(eid, cs.Comp.LERP_SCALE, lerp_scale)
        ecs.add_component(eid, cs.Comp.LERP_POSITION, lerp_pos)


def mk_text_label(txt, pos, font, color, renderer, layer=0, eid=None):
    """Create a sprite holding text.

    :param txt: The actual text
    :param pos: Position sprite
    :param font: Font to use for the text
    :param color: Text color
    :param layer: The sprite layer e.g. SpriteLayer.HUD
    :param eid: An optional fixed EntityID instead of a random uuid4

    Adds:
        - cs.Comp.SPRITE
        - cs.Comp.PRSA
    """
    prsa = cs.PRSA(pos=pos)
    sprite = sprite_from_text(txt, font, color, renderer, layer=layer)

    eid = ecs.create_entity(eid)
    ecs.add_component(eid, cs.Comp.PRSA, prsa)
    ecs.add_component(eid, cs.Comp.SPRITE, sprite)

    return eid


def mk_blinking_text(interval, crond, *args, **kwargs):
    """Convert a text label sprite into a blinking text.

    See `tnabxpr.launchers.mk_text_label`.

    This first creates a sprite component containing the rendered text.  Then
    it removes the sprite component but saves a reference to it in a cron job.

    For the blinking, it establishes 2 cronjobs, one who re-adds the saved
    sprite as a sprite component, and another one that removes it again, 0.5s
    apart.

    Adds:
        - cs.Comp.SPRITE
        - cs.Comp.PRSA
        - cs.Comp.CROND
    """

    eid = mk_text_label(*args, **kwargs)

    label = ecs.comp_of_eid(eid, cs.Comp.SPRITE)
    ecs.remove_component(eid, cs.Comp.SPRITE)

    on = Cooldown(1, cold=True)
    off = Cooldown(1)
    off.normalized = 0.5
    crond.add(on, lambda: ecs.update_component(eid, cs.Comp.SPRITE, label), True)
    crond.add(off, lambda: ecs.remove_component(eid, cs.Comp.SPRITE), True)

    return eid


def mk_cardstack(pos):
    """Draw the card stack in the bottom right gui.

    *FIXME* must be removed/reworked
    """

    offset = vec2(5, 2)
    pos = vec2(pos)
    card = CACHE['collection']['cards'][0]

    for i in range(3, 0, -1):
        mk_base_sprite('tileset_legacy', card, pos + i * offset, layer=SpriteLayer.HUD, scale=2)

    mk_base_sprite('tileset_legacy', card, pos, eid=Entity.CARDSTACK, layer=SpriteLayer.HUD, scale=2)


def mk_loot_drop(pos, target, amount):
    """Drop loot cards.

    *FIXME* must be removed/reworked
    """

    # ring = pe.Disk(8)
    ring = pe.Ring(1, 8, -90, 30, True)
    heartbeat = pe.Heartbeat(0.1)
    bullet_source = pe.BulletSource(randint(3, 5), ring, heartbeat, max_emits=amount)

    def factory(pos, momentum):
        card = choice(CACHE['collection']['cards'])
        momentum *= 150 + random() * 100
        # momentum *= 10
        lerp_angle = LerpThing(0, 360, 0.75, repeat=LTRepeat.LOOP)
        lerp_scale = LerpThing(0.1, 1, 0.5, repeat=LTRepeat.OFF)

        propnav = cs.TrackPropNav(Entity.CARDSTACK, allowed_angle=480, splash_radius=16)

        eid = mk_base_sprite('tileset_legacy', card, pos, scale=1.5)
        ecs.add_component(eid, cs.Comp.IS_LOOT, True)
        ecs.add_component(eid, cs.Comp.MOMENTUM, momentum)
        ecs.add_component(eid, cs.Comp.LERP_SCALE, lerp_scale)
        ecs.add_component(eid, cs.Comp.LERP_ANGLE, lerp_angle)
        ecs.add_component(eid, cs.Comp.TRACK_PROPNAV, propnav)

    prsa = cs.PRSA(pos=pos)
    emitter = cs.Emitter(bullet_source, factory)

    eid = ecs.create_entity()
    ecs.add_component(eid, cs.Comp.PRSA, prsa)
    ecs.add_component(eid, cs.Comp.EMITTER, emitter)


def mk_explosion(pos):
    """Create an explosion from particles.

    This calls `tnabxpr.launchers.mk_blast` with the following configuration:
        - duration = 0.75,
        - r_min = 8, r_max = 16,
        - scale_t0 = 0.125, scale_t1 = 0.5,
        - alpha_t0 = 255, alpha_t1 = 64,
        - shapes = C.BLAST_SPRITES,
        - layer = SpriteLayer.FX_GROUND
    """

    mk_blast(pos,
             duration=0.75,
             r_min=8, r_max=16,
             scale_t0=0.125, scale_t1=0.5,
             alpha_t0=255, alpha_t1=64,
             shapes=CACHE['collection']['blasts'],
             layer=SpriteLayer.FX_GROUND)


# sprite is recycled from previous entity
def mk_mob(pos, sprite):
    """Creates a random mob.

    :param pos: Initial positionn of the mob
    :param sprite: A sprite index into the cache

    Adds:
        - cs.Comp.IS_MOB
        - cs.Comp.SPRITE
        - cs.Comp.PRSA
        - cs.Comp.NOVA_BODY
        - cs.Comp.HEALTH
        - cs.Comp.DAMAGE
        - cs.Comp.PRSA_FROM_NOVA
        - cs.Comp.FOLLOWUP
        - cs.Comp.HITBOX

    The followup will createt an explosion.

    """

    prsa = cs.PRSA(pos=vec2(pos))

    space = G.space
    material = nova.Material(density=30, restitution=1.0)
    body = nova.RigidBody(type=nova.RigidBodyType.DYNAMIC,
                          material=material,
                          position=nova.Vector2(prsa.pos))

    body.linear_damping_scale = 9000
    shape = nova.ShapeFactory.circle(C.MOB_HITBOX)
    body.add_shape(shape)
    body.collision_filter.group = NovaCollisionGroup.ENEMIES
    nova_update_collision_filter(body, category=NovaCollisionGroup.ENEMIES,
                                 mask=(NovaCollisionGroup.BALLS
                                       | NovaCollisionGroup.PLAYER
                                       | NovaCollisionGroup.ENEMIES
                                       | NovaCollisionGroup.OBSTACLES))
    space.add_rigidbody(body)

    def add_explosion(eid):
        prsa = ecs.comp_of_eid(eid, cs.Comp.PRSA)

        mk_explosion(prsa.pos)

    eid = ecs.create_entity()
    ecs.add_component(eid, cs.Comp.IS_MOB, True)
    ecs.add_component(eid, cs.Comp.SPRITE, sprite)
    ecs.add_component(eid, cs.Comp.PRSA, prsa)
    ecs.add_component(eid, cs.Comp.NOVA_BODY, body)
    ecs.add_component(eid, cs.Comp.HEALTH, C.MOB_HEALTH_INITIAL)
    ecs.add_component(eid, cs.Comp.DAMAGE, C.MOB_DAMAGE_INITIAL)
    ecs.add_component(eid, cs.Comp.PRSA_FROM_NOVA, True)
    ecs.add_component(eid, cs.Comp.FOLLOWUP, (remove_entity_from_nova, add_explosion))
    ecs.add_component(eid, cs.Comp.HITBOX, C.MOB_HITBOX)


def mk_mob_impact(pos):
    """Create the dust cloud when the mob drops.

    This calls `tnabxpr.launchers.mk_blast` with the following configuration:
        - duration = 1
        - r_min = 16, r_max = 32
        - scale_t0 = 0.25, scale_t1 = 2
        - shapes = C.BLAST_SPRITES
        - layer = SpriteLayer.FX_GROUND
    """

    mk_blast(pos,
             duration=1,
             shapes=CACHE['collection']['blasts'],
             scale_t0=0.25, scale_t1=2,
             r_min=16, r_max=32,
             layer=SpriteLayer.FX_GROUND)


def mk_mob_drop(pos, mob_id=None):
    """Drop animation when mobs enter the arena.

    :param pos: Start position for the mob
    :param mob_id: An optional fixed sprite index.  Random sprite from C.MOBS_1BIT if missing.

    Adds:
        - cs.Comp.SPRITE
        - cs.Comp.PRSA
        - cs.Comp.LERP_SCALE
        - cs.Comp.LIFETIME
        - cs.Comp.FOLLOWUP

    Lifetime is over the drop.  After that, followup will launch the actual mob.

    """

    DROP_DURATION = 0.5

    play_sound(CACHE['audio']['mob-drop'])
    lerp_scale = LerpThing(5, 1, DROP_DURATION, repeat=LTRepeat.OFF)
    lifetime = Cooldown(DROP_DURATION)

    if mob_id is None:
        mob_id = choice(CACHE['collection']['mobs'])

    def followup(eid):
        prsa, sprite = ecs.comps_of_eid(eid, cs.Comp.PRSA, cs.Comp.SPRITE)
        mk_mob_impact(prsa.pos)
        mk_mob(prsa.pos, sprite)

    eid = mk_base_sprite('tileset_legacy', mob_id, pos, layer=SpriteLayer.ENEMIES)
    ecs.add_component(eid, cs.Comp.LERP_SCALE, lerp_scale)
    ecs.add_component(eid, cs.Comp.LIFETIME, lifetime)
    ecs.add_component(eid, cs.Comp.FOLLOWUP, followup)

    return eid


def mk_player(pos, grid) -> ecs.EntityID:
    """Create the player entity.

    :param pos: Start position for the player
    :param grid: The playfield grid, used to constrain the position


    Adds:
        - cs.Comp.SPRITE
        - cs.Comp.PRSA
        - cs.Comp.WORLD
        - cs.Comp.CIRCLE

    The circle visualizes the catch radius for balls.

    """

    circle = tcs.Circle(C.PLAYER_AIM_RADIUS, 'grey40', dashed=True)

    eid = mk_base_sprite('tileset_legacy', 'player', pos, layer=SpriteLayer.PLAYER, eid=Entity.PLAYER)
    ecs.add_component(eid, cs.Comp.WORLD, grid)
    ecs.add_component(eid, cs.Comp.CIRCLE, circle)
    ecs.add_component(eid, cs.Comp.AIM_DIRECTION, cs.angle_from_degrees(-90))

    return eid


def mk_playfield(grid):
    """Create the playfield.

    :param grid: The playfield grid

    Creates the full playfield.

    .. note:: 

        FIXME: Crazy that these are all individual entities. Should be a
        backdrop instead.

    Adds:
        - cs.Comp.SPRITE
        - cs.Comp.PRSA

    The circle visualizes the catch radius for balls.

    """
    mk_base_sprite('tileset_legacy', 'wall-nw', grid(0, 0).center, layer=SpriteLayer.GROUND)
    mk_base_sprite('tileset_legacy', 'wall-sw', grid(0, C.ROWS - 1).center, layer=SpriteLayer.GROUND)
    mk_base_sprite('tileset_legacy', 'wall-ne', grid(C.COLUMNS - 1, 0).center, layer=SpriteLayer.GROUND)
    mk_base_sprite('tileset_legacy', 'wall-se', grid(C.COLUMNS - 1, C.ROWS - 1).center, layer=SpriteLayer.GROUND)

    for x in range(1, C.COLUMNS - 1):
        mk_base_sprite('tileset_legacy', 'wall-n', grid(x, 0).center, layer=SpriteLayer.GROUND)
        mk_base_sprite('tileset_legacy', 'wall-s', grid(x, C.ROWS - 1).center, layer=SpriteLayer.GROUND)

    for y in range(1, C.ROWS - 1):
        mk_base_sprite('tileset_legacy', 'wall-w', grid(0, y).center, layer=SpriteLayer.GROUND)
        mk_base_sprite('tileset_legacy', 'wall-e', grid(C.COLUMNS - 1, y).center, layer=SpriteLayer.GROUND)

    for y in range(1, C.ROWS - 1):
        for x in range(1, C.COLUMNS - 1):
            mk_base_sprite('tileset_legacy', 'ground', grid(x, y).center, layer=SpriteLayer.GROUND)

def mk_shaker(eid):
    """Add a shake effect to an existing entity.

    :param eid: The existing entity ID

    Adds:
        - cs.Comp.SHAKE
    """

    prsa = ecs.comp_of_eid(eid, cs.Comp.PRSA)
    shake = tcs.Shake(distance=0.75, duration=Cooldown(0.5))

    ecs.add_component(eid, cs.Comp.SHAKE, shake)
