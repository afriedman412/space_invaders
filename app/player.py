# arena.py
from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass
class Player:
    """
    Single-line player sprite.
    """
    x: int = 0
    y: int = 0
    sprite: str = "__=^=__"

    @property
    def w(self) -> int:
        return len(self.sprite)

    @property
    def h(self) -> int:
        return 1

    def draw(self, buf: List[List[str]]) -> None:
        if 0 <= self.y < len(buf):
            row = buf[self.y]
            for i, ch in enumerate(self.sprite):
                xx = self.x + i
                if 0 <= xx < len(row) and ch != " ":
                    row[xx] = ch


@dataclass
class PlayerSpace:
    """
    Encapsulates "the player region/rules" inside the arena.
    Right now: just horizontal movement clamped to arena width.
    Later: bullets, cooldowns, lives, etc. can live here too.
    """
    arena_w: int
    arena_h: int
    player: Player

    def __post_init__(self) -> None:
        # Bottom row of playfield
        self.player.y = self.arena_h - 1
        self.player.x = max(0, (self.arena_w - self.player.w) // 2)

    def move_left(self) -> None:
        self.player.x = max(0, self.player.x - 1)

    def move_right(self) -> None:
        self.player.x = min(self.arena_w - self.player.w, self.player.x + 1)

    def update(self, dt: float) -> None:
        # Placeholder for future (cooldowns, bullets, etc.)
        pass

    def draw(self, buf: List[List[str]]) -> None:
        self.player.draw(buf)
