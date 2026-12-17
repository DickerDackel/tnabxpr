from enum import StrEnum, auto
from typing import NamedTuple

import pygame
import pygame._sdl2 as sdl2

from ddframework.cache import cache as CACHE
from pygame.typing import ColorLike

from tnabxpr.utils import Preserve


class CardBackFace(StrEnum):
    SOLID = auto()
    CHECKERED = auto()


class CardFront(NamedTuple):
    suit: str
    color: ColorLike | None = None
    scale: int = 1


class CardBack(NamedTuple):
    pattern: CardBackFace | None = None
    color: ColorLike | None = None


class Cardbash(NamedTuple):
    front: CardFront
    back: CardBack
    border_color: ColorLike | None = None
    background_color: ColorLike | None = None


def kitbash_card(card: Cardbash, *, sheet='card-kitbash', renderer) -> tuple[sdl2.Texture]:
    return
    kit = CACHE['texture'][sheet]
    atlas = CACHE['atlas'][sheet]
    rect = pygame.Rect(0, 0, 32, 48)

    def make_blank_card():
        with Preserve(renderer, 'draw_color', 'yellow'):
            renderer.draw_rect(rect)
        # with Preserve(kit, 'color', card.border_color):
        kit.draw(srcrect=atlas['frame-ti'], dstrect=atlas['frame-tl'].move_to(topleft=rect.topleft))
        # kit.draw(dstrect=atlas['frame-tr'].move_to(topright=rect.topright))
        # kit.draw(dstrect=atlas['frame-tl'].move_to(midleft=rect.midleft))
        # kit.draw(dstrect=atlas['frame-tl'].move_to(midright=rect.midright))
        # kit.draw(dstrect=atlas['frame-tl'].move_to(bottomleft=rect.bottomleft))
        # kit.draw(dstrect=atlas['frame-tl'].move_to(bottomright=rect.bottomright))

        # if card.background_color:
        #     with Preserve(kit, 'color', card.background_color):
        #         kit.draw(dstrect=atlas['background-tl'])
        #         kit.draw(dstrect=atlas['background-tr'].move_to(topright=rect.topright))
        #         kit.draw(dstrect=atlas['background-tl'].move_to(midleft=rect.midleft))
        #         kit.draw(dstrect=atlas['background-tl'].move_to(midright=rect.midright))
        #         kit.draw(dstrect=atlas['background-tl'].move_to(bottomleft=rect.bottomleft))
        #         kit.draw(dstrect=atlas['background-tl'].move_to(bottomright=rect.bottomright))

    front = sdl2.Texture(renderer, size=rect.size, target=True)
    front.blend_mode = pygame.BLENDMODE_BLEND
    with Preserve(renderer, 'target', front):
        make_blank_card()

        # print(f'--> {card.front.suit=}')
        # t_suit = CACHE['texture'].xpath(card.front.suit, early=True)
        # a_suit = CACHE['atlas'].xpath(card.front.suit)
        #
        # with Preserve(t_suit, 'color', card.front.color, True):
        #     t_suit.draw(dstrect=a_suit.scale_by(card.front.scale).move_to(center=rect.center))

    back = sdl2.Texture(renderer, size=rect.size, target=True)
    back.blend_mode = pygame.BLENDMODE_BLEND
    with Preserve(renderer, 'target', back):
        make_blank_card()

        # if card.back.pattern is not None:
        #     with Preserve(kit, 'color', card.back.color, True):
        #         kit.draw(dstrect=atlas[f'back-{card.back.pattern}-tl'])
        #         kit.draw(dstrect=atlas[f'back-{card.back.pattern}-tr'].move_to(topright=rect.topright))
        #         kit.draw(dstrect=atlas[f'back-{card.back.pattern}-tl'].move_to(midleft=rect.midleft))
        #         kit.draw(dstrect=atlas[f'back-{card.back.pattern}-tl'].move_to(midright=rect.midright))
        #         kit.draw(dstrect=atlas[f'back-{card.back.pattern}-tl'].move_to(bottomleft=rect.bottomleft))
        #         kit.draw(dstrect=atlas[f'back-{card.back.pattern}-tl'].move_to(bottomright=rect.bottomright))

    return front, back
