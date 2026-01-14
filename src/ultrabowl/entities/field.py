"""Football field rendering."""

import pygame

from ultrabowl.core.game_state import GameState
from ultrabowl.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    FIELD_LEFT, FIELD_RIGHT, FIELD_TOP, FIELD_BOTTOM,
    LEFT_ENDZONE_X, RIGHT_ENDZONE_X,
    GRASS_GREEN, DARK_GREEN, LINE_WHITE
)


class Field:
    """Football field rendering."""

    def __init__(self):
        self.width = SCREEN_WIDTH
        self.height = SCREEN_HEIGHT

        # Field dimensions
        self.field_width = RIGHT_ENDZONE_X - LEFT_ENDZONE_X  # Playing field (100 yards)
        self.pixels_per_yard = self.field_width / 100

    def yard_to_screen_x(self, yard_line: int) -> float:
        """Convert yard line (0-100) to screen X coordinate."""
        return LEFT_ENDZONE_X + (yard_line / 100) * self.field_width

    def screen_x_to_yard(self, screen_x: float) -> int:
        """Convert screen X to yard line."""
        yards = ((screen_x - LEFT_ENDZONE_X) / self.field_width) * 100
        return max(0, min(100, int(yards)))

    def draw(self, surface: pygame.Surface, gs: GameState) -> None:
        """Draw the football field."""
        # Green background
        surface.fill(GRASS_GREEN)

        # End zones
        left_endzone = pygame.Rect(FIELD_LEFT, FIELD_TOP, LEFT_ENDZONE_X - FIELD_LEFT, FIELD_BOTTOM - FIELD_TOP)
        right_endzone = pygame.Rect(RIGHT_ENDZONE_X, FIELD_TOP, FIELD_RIGHT - RIGHT_ENDZONE_X, FIELD_BOTTOM - FIELD_TOP)

        # Color end zones with team colors
        home_color = gs.home_team.primary_color if gs.home_team else DARK_GREEN
        away_color = gs.away_team.primary_color if gs.away_team else DARK_GREEN

        pygame.draw.rect(surface, home_color, left_endzone)
        pygame.draw.rect(surface, away_color, right_endzone)

        # Sidelines
        pygame.draw.line(surface, LINE_WHITE, (FIELD_LEFT, FIELD_TOP), (FIELD_RIGHT, FIELD_TOP), 4)
        pygame.draw.line(surface, LINE_WHITE, (FIELD_LEFT, FIELD_BOTTOM), (FIELD_RIGHT, FIELD_BOTTOM), 4)

        # End lines
        pygame.draw.line(surface, LINE_WHITE, (FIELD_LEFT, FIELD_TOP), (FIELD_LEFT, FIELD_BOTTOM), 4)
        pygame.draw.line(surface, LINE_WHITE, (FIELD_RIGHT, FIELD_TOP), (FIELD_RIGHT, FIELD_BOTTOM), 4)

        # Goal lines
        pygame.draw.line(surface, LINE_WHITE, (LEFT_ENDZONE_X, FIELD_TOP), (LEFT_ENDZONE_X, FIELD_BOTTOM), 4)
        pygame.draw.line(surface, LINE_WHITE, (RIGHT_ENDZONE_X, FIELD_TOP), (RIGHT_ENDZONE_X, FIELD_BOTTOM), 4)

        # Yard lines (every 10 yards)
        font = pygame.font.Font(None, 28)
        for i in range(1, 10):
            x = int(LEFT_ENDZONE_X + i * (self.field_width / 10))
            pygame.draw.line(surface, LINE_WHITE, (x, FIELD_TOP), (x, FIELD_BOTTOM), 2)

            # Yard numbers
            yard = i * 10 if i <= 5 else (10 - i) * 10
            if yard > 0:
                text = font.render(str(yard), True, LINE_WHITE)
                # Top number
                surface.blit(text, (x - text.get_width() // 2, FIELD_TOP - 25))
                # Bottom number
                surface.blit(text, (x - text.get_width() // 2, FIELD_BOTTOM + 5))

        # 5-yard lines (thinner)
        for i in range(1, 20):
            if i % 2 == 1:  # Skip the 10-yard lines we already drew
                x = int(LEFT_ENDZONE_X + i * (self.field_width / 20))
                pygame.draw.line(surface, LINE_WHITE, (x, FIELD_TOP), (x, FIELD_BOTTOM), 1)

        # Hash marks (simplified - just center field indicators)
        center_y = (FIELD_TOP + FIELD_BOTTOM) // 2
        for i in range(21):
            x = int(LEFT_ENDZONE_X + i * (self.field_width / 20))
            pygame.draw.line(surface, LINE_WHITE, (x, center_y - 5), (x, center_y + 5), 2)

        # Line of scrimmage (blue)
        los_x = int(self.yard_to_screen_x(gs.ball_position))
        pygame.draw.line(surface, (0, 100, 255), (los_x, FIELD_TOP), (los_x, FIELD_BOTTOM), 4)

        # First down marker (yellow)
        fd_x = int(self.yard_to_screen_x(gs.first_down_marker))
        pygame.draw.line(surface, (255, 255, 0), (fd_x, FIELD_TOP), (fd_x, FIELD_BOTTOM), 4)

        # Draw "LOS" and "1ST" labels
        font_small = pygame.font.Font(None, 22)
        los_label = font_small.render("LOS", True, (0, 100, 255))
        surface.blit(los_label, (los_x - 12, FIELD_TOP - 20))

        fd_label = font_small.render("1ST", True, (255, 255, 0))
        surface.blit(fd_label, (fd_x - 12, FIELD_TOP - 20))
