from dataclasses import dataclass
from pprint import pprint
from random import choice, random
from typing import NamedTuple

import glm
import nova
import pygame
import tinyecs as ecs
import tinyecs.compsys as cs

from aenum import extend_enum
from ddframework.cache import cache as CACHE
from ddframework.soundpool import play_sound
from glm import vec2
from pgcooldown import Cooldown, LerpThing
from pygame.typing import ColorLike
from tinyecs import EntityID

import tnabxpr.config as C
import tnabxpr.globals as G

from tnabxpr.types import Entity
from tnabxpr.utils import draw_circle


extend_enum(cs.Comp, 'AIM_DIRECTION')
extend_enum(cs.Comp, 'BLINK_TEXT')
extend_enum(cs.Comp, 'CATCHABLE')
extend_enum(cs.Comp, 'CIRCLE')
extend_enum(cs.Comp, 'COLOR')
extend_enum(cs.Comp, 'DAMAGE')
extend_enum(cs.Comp, 'HEALTH')
extend_enum(cs.Comp, 'HITBOX')
extend_enum(cs.Comp, 'IS_BALL')
extend_enum(cs.Comp, 'IS_LOOT')
extend_enum(cs.Comp, 'IS_MOB')
extend_enum(cs.Comp, 'IS_PASSTHROUGH')
extend_enum(cs.Comp, 'IS_SQUADRON')
extend_enum(cs.Comp, 'IS_WALL')
extend_enum(cs.Comp, 'MARCH_COOLDOWN')
extend_enum(cs.Comp, 'NOVA_BODY')
extend_enum(cs.Comp, 'ORBIT_AIM')
extend_enum(cs.Comp, 'PRSA_FROM_NOVA')
extend_enum(cs.Comp, 'PRSA_TO_NOVA')
extend_enum(cs.Comp, 'POINTS')
extend_enum(cs.Comp, 'RECT')
extend_enum(cs.Comp, 'SHAKE')


class OrbitAim(NamedTuple):
    anchor: str
    target: str
    radius: float


class Shake(NamedTuple):
    """Let an entity shake in place, e.g. after a hit.

    :param distance: The amount of shake in pixels
    :param duration: The time the entity will shake

    The accompanying system will directly overwrite prsa.offset.  Make sure
    you don't have 2 concurrent systems using this.
    """

    distance: float
    duration: Cooldown


class Circle(NamedTuple):
    """A component to draw a circle.

    :param radius: The radius of the circle
    :param color: The draw color
    :param steps: Segments to create the circle from
    :param dashed: If the segments will be drawn dashed or not

    .. note::

        OpenGL and thus sdl2 don't support circle drawing.  Circles are
        created from a number of lines, which is controlled by the step
        parameter. If you have a lot of small entities, it makes sense to
        reduce the number of steps to e.g. something like 8.
    """

    radius: float
    color: ColorLike
    steps: int = 36
    dashed: bool = False


def sys_catch_ball(eid, prsa, body, is_ball, *, player):
    """Add a TARGET_PROPNAV comp to a ball when it's close to the player.

    :param prsa: The PRSA transform object of the entity
    :param body: The nova body of the entity
    :param is_ball: A flag component to target this system
    :param player: The eid of the player to propnav towards

    """

    if ecs.eid_has(eid, cs.Comp.TRACK_PROPNAV): return

    pprsa = ecs.comp_of_eid(player, cs.Comp.PRSA)
    delta = prsa.pos - pprsa.pos
    momentum = vec2(*body.linear_velocity)

    if glm.dot(delta, momentum) < 0 and glm.length(delta) < C.PLAYER_CATCH_RADIUS:
        # nova no longer responsible for this ball
        ecs.remove_component(eid, cs.Comp.NOVA_BODY)
        G.space.remove_rigidbody(body)

        momentum = vec2(*body.linear_velocity)
        prsa.pos = vec2(*body.position)

        track = cs.TrackPropNav(player, allowed_angle=720, splash_radius=16)
        ecs.add_component(eid, cs.Comp.TRACK_PROPNAV, track)
        ecs.add_component(eid, cs.Comp.MOMENTUM, momentum)


def sys_bulk_march(entities):
    """Make all the mobs take a step.

    :param eid: The entity ID of for the components.
    :param prsa: The PRSA transform object of the entity
    :param body: The nova body of the entity
    :param march_cooldown: Timeout between steps

    """

    # Don't play a sound for each individual sprite
    sfx = False

    for eid, prsa, body in entities:
        sfx = True

        body.position += nova.Vector2(0, C.MOB_MARCH_STEP)
        prsa.pos = vec2(*body.position)

    if sfx:
        snd = choice(C.MARCHING_SOUNDS)
        play_sound(CACHE['audio'][snd])


def sys_draw_circle(eid, prsa, circle, *, renderer):
    """Draw a circle for debugging purposes (mostly).

    :param prsa: The PRSA transform object of the entity
    :param circle: A `Circle` configuration object
    :param renderer: The SDL2 renderer, must be provided by the caller
    """

    draw_circle(renderer,
                prsa.pos,
                circle.radius,
                steps=circle.steps,
                dashed=circle.dashed,
                color=circle.color)


def sys_draw_nova_aabb(eid, body, *, renderer, color='cyan'):
    """Draw nova bounding boxes for debugging purposes.

    :param eid: The entity ID
    :param body: The nova body
    """

    bkp_color = renderer.draw_color
    renderer.draw_color = 'cyan'
    r = pygame.Rect(body.aabb.min_x,
                    body.aabb.min_y,
                    body.aabb.max_x - body.aabb.min_x,
                    body.aabb.max_y - body.aabb.min_y)
    renderer.draw_rect(r)

    renderer.draw_color = bkp_color


def sys_draw_nova_shape(eid, body, *, renderer, color='yellow'):
    """Draw nova shapes for debugging purposes.

    :param eid: The entity ID
    :param body: The nova body
    """

    bkp_color = renderer.draw_color
    renderer.draw_color = color

    anchor = body.position
    for shape in body.iter_shapes():
        if isinstance(shape, nova.shape.Circle):
            pos = (shape.center + anchor).to_tuple()
            draw_circle(renderer, pos, shape.radius, color=color)

        elif isinstance(shape, nova.shape.Polygon):
            p0 = (shape.vertices[0] + anchor).to_tuple()

            for v in shape.vertices[1:]:
                p1 = (v + anchor).to_tuple()
                renderer.draw_line(p0, p1)
                p0 = p1

            p0 = (shape.vertices[0] + anchor).to_tuple()
            renderer.draw_line(p0, p1)

        else:
            print(shape)

    renderer.draw_color = bkp_color


def sys_orbit_aim(eid, prsa, orbit_aim):
    pprsa = ecs.comp_of_eid(orbit_aim.anchor, cs.Comp.PRSA)
    tprsa = ecs.comp_of_eid(orbit_aim.target, cs.Comp.PRSA)

    delta = tprsa.pos - pprsa.pos

    direction = glm.normalize(delta) if delta else vec2(1, 0)
    prsa.pos = pprsa.pos + direction * orbit_aim.radius
    prsa.rotation = cs.angle_of(delta)


def sys_prsa_from_nova(eid, prsa, body, prsa_from_nova):
    """Overwrite the PRSA with the position from the nova body.

    :param prsa: The PRSA transform object of the entity
    :param body: The nova body of the entity
    :param prsa_from_body: A flag component to aim this system

    """
    prsa.pos = vec2(*body.position)


def sys_prsa_and_momentum_to_nova(eid, prsa, momentum, body, prsa_to_nova):
    """Overwrite nova body and momentum from prsa and momentum.

    :param prsa: The PRSA transform object of the entity
    :param momentum: The momentum of the entity
    :param body: The nova body of the entity
    :param prsa_to_body: A flag component to aim this system

    """
    body.position = nova.Vector2(*prsa.pos)
    body.linear_velocity = nova.Vector2(*momentum)
    print('to_nova')


def sys_shake(eid, shake, prsa):
    """Add a shake effect to an entity.

    :param prsa: The PRSA transform object of the entity
    :param shake: A :class:`Shake` config object

    The shake does not actually impact the position of the entity.  Instead
    the PRSA contains an offset field which is used by the draw systems.  This
    makes sure, that adding shake to an object will not bring it of course.
    """

    if shake.duration.cold():
        ecs.remove_component(eid, cs.Comp.SHAKE)

    angle = glm.two_pi() * random()
    prsa.offset = glm.rotate(vec2(shake.distance), angle)


def sys_aim_angle(eid, aim_direction, *, dt):
    delta = G.mr.x * C.MOUSE_SPEED_SCALE
    angle = (aim_direction + delta + 180) % 360 - 180
    ecs.update_component(eid, cs.Comp.AIM_DIRECTION, angle)
