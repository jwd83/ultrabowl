"""Football entity for passes."""

import math
import pygame


class Ball:
    """Football entity for passes."""

    BALL_COLOR = (139, 69, 19)  # Brown
    LACES_COLOR = (255, 255, 255)

    def __init__(self):
        self.x = 0.0
        self.y = 0.0
        self.target_x = 0.0
        self.target_y = 0.0
        self.speed = 380.0  # pixels per second
        self.in_flight = False
        self.arrived = False
        self.flight_time = 0.0

    @property
    def position(self) -> tuple[float, float]:
        return (self.x, self.y)

    def throw_to(self, from_x: float, from_y: float, to_x: float, to_y: float) -> None:
        """Start ball flight from thrower to target."""
        self.x = from_x
        self.y = from_y
        self.target_x = to_x
        self.target_y = to_y
        self.in_flight = True
        self.arrived = False
        self.flight_time = 0.0

    def update(self, dt: float) -> None:
        """Update ball position during flight."""
        if not self.in_flight:
            return

        self.flight_time += dt

        dx = self.target_x - self.x
        dy = self.target_y - self.y
        dist = math.sqrt(dx**2 + dy**2)

        if dist < 25:
            self.arrived = True
            self.in_flight = False
            return

        # Move toward target
        if dist > 0:
            self.x += (dx / dist) * self.speed * dt
            self.y += (dy / dist) * self.speed * dt

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the football."""
        if not self.in_flight:
            return

        # Draw football (ellipse)
        ball_rect = pygame.Rect(int(self.x) - 10, int(self.y) - 6, 20, 12)
        pygame.draw.ellipse(surface, self.BALL_COLOR, ball_rect)
        pygame.draw.ellipse(surface, (0, 0, 0), ball_rect, 1)

        # Draw laces
        pygame.draw.line(
            surface, self.LACES_COLOR,
            (int(self.x) - 3, int(self.y)),
            (int(self.x) + 3, int(self.y)),
            2
        )

    def reset(self) -> None:
        """Reset ball state."""
        self.in_flight = False
        self.arrived = False
        self.flight_time = 0.0
