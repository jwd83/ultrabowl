"""Defensive player entity with tackling and coverage."""

import random
from typing import Optional, Tuple

from ultrabowl.entities.player import Player, PlayerPosition, PlayerState, PlayerStats


class DefensivePlayer(Player):
    """Defensive player with tackling and coverage abilities."""

    def __init__(
        self,
        x: float,
        y: float,
        position: PlayerPosition,
        team_color: tuple[int, int, int],
        stats: PlayerStats | None = None
    ):
        super().__init__(x, y, position, team_color, stats)
        self.zone: Optional[Tuple[float, float]] = None  # Zone coverage center
        self.man_assignment: Optional[Player] = None  # Player to cover in man
        self.pursuit_target: Optional[Player] = None
        self.start_x = x
        self.start_y = y

    def attempt_tackle(self, ball_carrier: Player) -> bool:
        """Attempt to tackle the ball carrier. Returns True if successful."""
        # Check distance
        dx = ball_carrier.x - self.x
        dy = ball_carrier.y - self.y
        dist = (dx**2 + dy**2) ** 0.5

        if dist > 30:  # Too far
            return False

        # Base tackle chance from tackling stat
        tackle_chance = self.stats.tackling + 30

        # Ball carrier evasion from agility
        evade_chance = ball_carrier.stats.agility

        # State modifiers
        if ball_carrier.state == PlayerState.SPINNING:
            evade_chance += 35
        elif ball_carrier.state == PlayerState.JUKING:
            evade_chance += 25
        elif ball_carrier.state == PlayerState.DIVING:
            tackle_chance += 25  # Easier to tackle diving player

        # Diving tackle bonus
        if self.is_diving:
            tackle_chance += 35

        # Calculate final success
        success_chance = tackle_chance - (evade_chance // 2)
        success_chance = max(10, min(95, success_chance))  # Clamp 10-95%

        return random.randint(1, 100) <= success_chance

    def reset_position(self) -> None:
        """Reset to starting position for new play."""
        self.x = self.start_x
        self.y = self.start_y
        self.vx = 0
        self.vy = 0
        self.pursuit_target = None
        self.state = PlayerState.IDLE
        self.rect.center = (int(self.x), int(self.y))
