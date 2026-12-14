from pathlib import Path
from random import random

import glm
import pygame
import pygame._sdl2.video as sdl2
import tinyecs as ecs
import tinyecs.compsys as cs

from ddframework.cache import Cache
from glm import vec2


def add_followup(eid, followup):
    if ecs.eid_has(eid, cs.Comp.FOLLOWUP):
        # Note, set(set()) doesn't nest but flatten
        f = {ecs.comp_of_eid(eid, cs.Comp.FOLLOWUP)}
        f.add(followup)
        ecs.update_component(eid, cs.Comp.FOLLOWUP, f)
    else:
        ecs.add_component(eid, cs.Comp.FOLLOWUP, followup)


def draw_circle(renderer, pos, radius, color='white', steps=36, dashed=False):
    v = p0 = vec2(radius, 0)
    phi = 360 / steps

    bkp_color = renderer.draw_color
    renderer.draw_color = color

    for i in range(steps + 1):
        p1 = glm.rotate(v, glm.radians(i * phi))
        if not dashed or dashed and i % 2:
            renderer.draw_line(glm.round(p0 + pos), glm.round(p1 + pos))
        p0 = p1

    renderer.draw_color = bkp_color


def load_spritesheet(fname, renderer, size, offset, colorkey=None):
    image = pygame.image.load(fname)
    if colorkey is not None:
        image.set_colorkey(colorkey)

    texture = sdl2.Texture.from_surface(renderer, image)

    # Kenney sheets sometimes come with a sprite size of 16 on a grid of 17, but
    # leave that last spacing pixel away.
    w, h = image.get_size()
    d, m = divmod(w, offset)
    if m:
        d += 1
        w = offset * d
    d, m = divmod(h, offset)
    if m:
        d += 1
        h = offset * d

    steps_x = w // offset
    steps_y = h // offset

    sprites = {f'{y * steps_x + x}': pygame.Rect(x * offset, y * offset, size, size)
               for x in range(steps_x)
               for y in range(steps_y)}

    return texture, sprites


def load_texture(fname, *, renderer, name='__texture__', colorkey=None):
    image = pygame.image.load(fname)
    if colorkey is not None:
        image.set_colorkey(colorkey)

    texture = sdl2.Texture.from_surface(renderer, image)
    atlas = {name: texture.get_rect()}

    return texture, atlas


def random_vector(min_speed, max_speed):
    angle = glm.radians(random() * 360)
    length = min_speed + random() * (max_speed - min_speed)
    v = glm.vec2(1, 0) * length

    return glm.rotate(v, angle)


def sprite_from_text(txt, font, color, renderer, layer=0, eid=None):
    label = font.render(txt, False, color)
    texture = sdl2.Texture.from_surface(renderer, label)
    srcrect = label.get_rect()

    return cs.TSprite(texture, srcrect, layer=layer)


def load_media(fname: str, assets: Path, cache: Cache, renderer: sdl2.Renderer) -> None:
    """Load a media list file directly into the cache.

    :param fname: The list file
    :param renderer: The renderer is required to convert an image into a texture
    :returns: None
    """

    def _load_texture(fname, colorkey, renderer):
        image = pygame.image.load(fname)

        if colorkey is not None:
            image.set_colorkey(colorkey)

        texture = sdl2.Texture.from_surface(renderer, image)
        rect = texture.get_rect()
        return texture, rect

    with open(fname) as f:
        defs = [_.split() for _ in f.readlines()]

    sheet_grid = {}

    for entry in defs:
        if len(entry) == 0: continue
        if entry[0].startswith('#'): continue

        match entry:
            case ['sheet', fname, colorkey, cell_size, cell_spacing]:
                cell_size, cell_spacing = int(cell_size), int(cell_spacing)
                if colorkey == '-':
                    colorkey = None

                path = assets / fname
                name = path.stem

                texture, rect = _load_texture(path, colorkey, renderer)
                cache['texture'][name] = texture
                cache['atlas'][name]['__texture__'] = rect
                sheet_grid[name] = (cell_size, cell_spacing)

            case ['image', fname, colorkey]:
                if colorkey == '-':
                    colorkey = None

                path = assets / fname
                name = path.stem

                texture, rect = _load_texture(path, colorkey, renderer)
                cache['texture'][name] = texture
                cache['atlas'][name]['0'] = rect

            case ['sprite', sheet, name, index]:
                index = int(index)

                size, offset = sheet_grid[sheet]
                step = size + offset
                sheet_rect = cache['atlas'][sheet]['__texture__']

                num_x, m = divmod(sheet_rect.width, step)
                if m: num_x += 1

                y, x = divmod(index, num_x)
                cache['atlas'][sheet][name] = pygame.Rect(x * step, y * step, size, size)

            case ['audio', fname, volume]:
                volume = 1 if volume == '-' else float(volume)

                path = assets / fname
                name = path.stem
                sound = pygame.mixer.Sound(path)
                sound.set_volume(volume)
                cache['audio'][name] = sound

            case ['collection', name, *items]:
                cache['collection'][name] = list(items)

            case _:
                raise ValueError(f'Unexpected command {" ".join(entry)}')
