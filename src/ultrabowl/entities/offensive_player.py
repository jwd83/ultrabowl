"""Offensive player entity with route running."""

from typing import List, Tuple, Optional

from ultrabowl.entities.player import Player, PlayerPosition, PlayerState, PlayerStats


class OffensivePlayer(Player):
    """Offensive player with route running and pass catching."""

    def __init__(
        self,
        x: float,
        y: float,
        position: PlayerPosition,
        team_color: tuple[int, int, int],
        stats: PlayerStats | None = None
    ):
        super().__init__(x, y, position, team_color, stats)
        self.route: List[Tuple[float, float]] = []  # Absolute waypoint positions
        self.route_index = 0
        self.start_x = x
        self.start_y = y

    def set_route(self, route_offsets: List[Tuple[float, float]]) -> None:
        """Set route from offsets relative to starting position."""
        self.route = [(self.start_x + dx, self.start_y + dy) for dx, dy in route_offsets]
        self.route_index = 0

    def run_route(self, dt: float) -> None:
        """Follow assigned route."""
        if not self.route or self.route_index >= len(self.route):
            return

        if self.has_ball:
            return  # Don't run routes if we have the ball

        self.state = PlayerState.ROUTE_RUNNING
        target_x, target_y = self.route[self.route_index]

        # Move toward waypoint
        dx = target_x - self.x
        dy = target_y - self.y
        dist = (dx**2 + dy**2) ** 0.5

        if dist < 15:
            # Reached waypoint, move to next
            self.route_index += 1
        elif dist > 0:
            # Move toward target
            self.move(dx / dist, dy / dist)

    def reset_position(self) -> None:
        """Reset to starting position for new play."""
        self.x = self.start_x
        self.y = self.start_y
        self.vx = 0
        self.vy = 0
        self.route = []
        self.route_index = 0
        self.has_ball = False
        self.state = PlayerState.IDLE
        self.rect.center = (int(self.x), int(self.y))
