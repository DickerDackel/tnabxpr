from enum import StrEnum, auto
from typing import NamedTuple

import pygame
import pygame._sdl2 as sdl2

from ddframework.cache import cache as CACHE
from pygame.typing import ColorLike

from tnabxpr.utils import preserve


class CardBackFace(StrEnum):
    NONE = auto()
    SOLID = auto()
    CHECKERED = auto()


class CardFront(NamedTuple):
    suit: str
    color: ColorLike = 'white'
    scale: int = 1


class CardBack(NamedTuple):
    pattern: CardBackFace | None = None
    color: ColorLike = 'white'


class Cardbash(NamedTuple):
    front: CardFront
    back: CardBack
    border_color: ColorLike = 'white'
    background_color: ColorLike = 'white'


def kitbash_card(card: Cardbash, *, sheet='card-kitbash', renderer) -> tuple[sdl2.Texture]:
    kit = CACHE['texture'][sheet]
    atlas = CACHE['atlas'][sheet]
    rect = pygame.Rect(0, 0, 32, 48)

    def make_blank_card():
        if card.background_color:
            with preserve(kit, 'color', card.background_color):
                kit.draw(srcrect=atlas['background-tl'], dstrect=atlas['background-tl'].move_to(topleft=rect.topleft))
                kit.draw(srcrect=atlas['background-tr'], dstrect=atlas['background-tr'].move_to(topright=rect.topright))
                kit.draw(srcrect=atlas['background-ml'], dstrect=atlas['background-ml'].move_to(midleft=rect.midleft))
                kit.draw(srcrect=atlas['background-mr'], dstrect=atlas['background-mr'].move_to(midright=rect.midright))
                kit.draw(srcrect=atlas['background-bl'], dstrect=atlas['background-bl'].move_to(bottomleft=rect.bottomleft))
                kit.draw(srcrect=atlas['background-br'], dstrect=atlas['background-br'].move_to(bottomright=rect.bottomright))

        with preserve(kit, 'color', card.border_color):
            kit.draw(srcrect=atlas['frame-tl'], dstrect=atlas['frame-tl'].move_to(topleft=rect.topleft))
            kit.draw(srcrect=atlas['frame-tr'], dstrect=atlas['frame-tr'].move_to(topright=rect.topright))
            kit.draw(srcrect=atlas['frame-ml'], dstrect=atlas['frame-ml'].move_to(midleft=rect.midleft))
            kit.draw(srcrect=atlas['frame-mr'], dstrect=atlas['frame-mr'].move_to(midright=rect.midright))
            kit.draw(srcrect=atlas['frame-bl'], dstrect=atlas['frame-bl'].move_to(bottomleft=rect.bottomleft))
            kit.draw(srcrect=atlas['frame-br'], dstrect=atlas['frame-br'].move_to(bottomright=rect.bottomright))

    front = sdl2.Texture(renderer, size=rect.size, target=True)
    front.blend_mode = pygame.BLENDMODE_BLEND

    with preserve(renderer, 'target', front):
        make_blank_card()

        t_suit = CACHE['texture'].xpath(card.front.suit, early=True)
        a_suit = CACHE['atlas'].xpath(card.front.suit)

        with preserve(t_suit, 'color', card.front.color):
            t_suit.draw(srcrect=a_suit, dstrect=a_suit.scale_by(card.front.scale).move_to(center=rect.center))

    back = sdl2.Texture(renderer, size=rect.size, target=True)
    back.blend_mode = pygame.BLENDMODE_BLEND

    with preserve(renderer, 'target', back):
        make_blank_card()

        if card.back.pattern is not CardBackFace.NONE:
            pfx = f'back-{str(card.back.pattern)}'
            with preserve(kit, 'color', card.back.color):
                kit.draw(srcrect=atlas[f'{pfx}-tl'], dstrect=atlas[f'{pfx}-tl'].move_to(topleft=rect.topleft))
                kit.draw(srcrect=atlas[f'{pfx}-tr'], dstrect=atlas[f'{pfx}-tr'].move_to(topright=rect.topright))
                kit.draw(srcrect=atlas[f'{pfx}-ml'], dstrect=atlas[f'{pfx}-ml'].move_to(midleft=rect.midleft))
                kit.draw(srcrect=atlas[f'{pfx}-mr'], dstrect=atlas[f'{pfx}-mr'].move_to(midright=rect.midright))
                kit.draw(srcrect=atlas[f'{pfx}-bl'], dstrect=atlas[f'{pfx}-bl'].move_to(bottomleft=rect.bottomleft))
                kit.draw(srcrect=atlas[f'{pfx}-br'], dstrect=atlas[f'{pfx}-br'].move_to(bottomright=rect.bottomright))

    return front, back
