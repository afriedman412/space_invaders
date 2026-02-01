# arena.py
from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .enemies import Enemies
from .player import PlayerSpace


def ansi_clear_and_home() -> None:
    # Clear screen + move cursor to top-left
    # (Works in most terminals.)
    print("\x1b[H\x1b[2J", end="")


def ansi_home_only() -> None:
    # Move cursor to top-left without clearing
    print("\x1b[H", end="")


@dataclass
class Arena:
    """
    Owns world state and composes a character buffer for rendering.
    inner_w x inner_h is the playable area; a border is added around it.
    """
    inner_w: int
    inner_h: int
    enemies: Enemies
    player_space: PlayerSpace

    running: bool = True
    t: float = 0.0

    def update(self, dt: float) -> None:
        self.t += dt

        self.enemies.update(dt, arena_w=self.inner_w, arena_h=self.inner_h)
        self.player_space.update(dt)

        # Stop condition for now: if enemies reach bottom.
        _, form_h = self.enemies.formation_size_chars()
        if self.enemies.y + form_h >= self.inner_h:
            self.running = False

        if self.enemies.count_alive() == 0:
            self.running = False

    def _make_inner_buffer(self) -> List[List[str]]:
        return [[" " for _ in range(self.inner_w)] for _ in range(self.inner_h)]

    def compose_frame_lines(self) -> List[str]:
        """
        Returns lines for the entire frame INCLUDING border.
        """
        buf = self._make_inner_buffer()

        self.enemies.draw(buf)
        self.player_space.draw(buf)

        top = "+" + ("-" * self.inner_w) + "+"
        lines = [top]
        for row in buf:
            lines.append("|" + "".join(row) + "|")
        lines.append(top)
        return lines
