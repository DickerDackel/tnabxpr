from pathlib import Path
from random import random
from typing import Any

import glm
import pygame
import pygame._sdl2.video as sdl2
import tinyecs as ecs
import tinyecs.compsys as cs

from ddframework.cache import Cache
from glm import vec2


class Preserve:
    """Context manager to temporarily change a class attribute.

    :param object: The object that holds the attribute
    :param attribute: The name of the attribute to preserve
    :param value: The value to set temporarily
    :param none_means_nop: If this is true and the given value is None, don't even assign it

    Use this e.g. to change renderer.draw_color or texture.color.
    """

    def __init__(self, obj: object, attr: str, value: Any, none_means_nop: bool = False) -> None:
        self.obj = obj
        self.attr = attr
        self.value = value
        self.none_means_nop = none_means_nop

    def __enter__(self):
        if not (self.value is None and self.none_means_nop):
            self.preserve = getattr(self.obj, self.attr)
            setattr(self.obj, self.attr, self.value)

        return self

    def __exit__(self, exception, message, stacktrace):
        if not (self.value is None and self.none_means_nop):
            setattr(self.obj, self.attr, self.preserve)

        return False


def add_followup(eid, fn):
    """Helper function to add or extend followups.

    :param eid: The entity ID
    :param fn: The callback function to add
    """

    if ecs.eid_has(eid, cs.Comp.FOLLOWUP):
        # Note, set(set()) doesn't nest but flatten
        f = {ecs.comp_of_eid(eid, cs.Comp.FOLLOWUP)}
        f.add(fn)
        ecs.update_component(eid, cs.Comp.FOLLOWUP, f)
    else:
        ecs.add_component(eid, cs.Comp.FOLLOWUP, fn)


def draw_circle(renderer, center, radius, color='white', steps=36, dashed=False):
    """Draw an sdl2 circle.

    :param renderer: The renderer is required for drawing operations.
    :param center: The center position of the circle
    :param radius: The radius of the circle
    :param color: An optional color, default is 'white'
    :param steps: The number of steps in the ngon
    :param dashed: Skip every other segment or not?

    The graphical backend for sdl2 doesn't support primitive circle drawing.
    This function creates an n-gon of `steps` segments.
    """

    v = p0 = vec2(radius, 0)
    phi = 360 / steps

    bkp_color = renderer.draw_color
    renderer.draw_color = color

    for i in range(steps + 1):
        p1 = glm.rotate(v, glm.radians(i * phi))
        if not dashed or dashed and i % 2:
            renderer.draw_line(glm.round(p0 + center), glm.round(p1 + center))
        p0 = p1

    renderer.draw_color = bkp_color


def random_vector() -> vec2:
    """Return a normalized vector pointing in a random direction.

    :returns: The vector
    """

    angle = glm.radians(random() * 360)
    v = vec2(1, 0)

    return glm.rotate(v, angle)


def sprite_from_text(txt, font, color, renderer, layer=0):
    """Create a ``tinyecs.compsys.sdl2.TSprite`` from the given text.

    :param txt: The text
    :param font: The font to render the text in
    :param color: The color for the text, the background will be transparent
    :param renderer: The renderer is mandatory to convert the font surface into a texture
    :param layer: An optional sprite layer
    :return: The generated ``tinyecs.compsys.sdl2.TSprite``
    """

    label = font.render(txt, False, color)
    texture = sdl2.Texture.from_surface(renderer, label)
    srcrect = label.get_rect()

    return cs.TSprite(texture, srcrect, layer=layer)


def _load_texture(fname, colorkey, renderer):
    """Internal helper to load an image and convert it into a texture.

    :param fname: The filename to load
    :param colorkey: An optional color key for images without alpha channel
    :param renderer: The renderer is mandatory to convert the image into a texture
    :returns: The texture and its rect
    """

    image = pygame.image.load(fname)

    if colorkey is not None:
        image.set_colorkey(colorkey)

    texture = sdl2.Texture.from_surface(renderer, image)
    rect = texture.get_rect()
    return texture, rect


def load_media(fname: str, assets: Path, cache: Cache, renderer: sdl2.Renderer) -> None:
    """Load a media list file directly into the cache.

    :param fname: The list file
    :param renderer: The renderer is required to convert an image into a texture
    :returns: None

    Understands the following commands in list files:

    ``sheet FILENAME COLORKEY CELL-SIZE CELL-OFFSET``

        - sheet: The verbatim command
        - FILENAME: The filename of the image for the sprite sheet
        - COLORKEY: A colorkey in case of an image without alpha channel or '-' for none
        - CELL-SIZE: The size of a single sprite cell in pixels
        - CELL-OFFSET: The amount of pixels between sprites on the sheet

    ``image FILENAME COLORKEY``

        - image: The verbatim command
        - FILENAME: The filename of the image to load
        - COLORKEY: A colorkey in case of an image without alpha channel or '-' for none

    ``sprite SHEET NAME INDEX``

        - sprite: The verbatim command
        - SHEET: A spritesheet as loaded above with the `sheet` command
        - NAME: The name of the sprite in the cache
        - INDEX: The index number of the sprite on the sheet.  Use `sprite-finder`.

    ``audio FILENAME VOLUME``

        - audio: The verbatim command
        - FILENAME: The name of the sound to load
        - VOLUME: An optional volume to set for the sound or '-' to leave the default.

    ``collection NAME LIST...``

        - collection: The verbatim command
        - NAME: The name of the collection
        - LIST...: The item names that build this list.

    All given filenames will have their basename without extension as cache key.

    - sheets go into `cache['texture'][name]` and `cache['atlas'][name]['__texture__']`
    - images go into `cache['texture'][name]` and `cache['atlas'][name]['0']`
    - sprites don't store an image, only a rect in the atlas at `cache['atlas'][sheet][name]`
    - audio files go into `cache['audio'][name]`
    - collections go into `cache['collection'][name]`

    """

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
