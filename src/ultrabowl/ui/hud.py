"""In-game heads-up display."""

import pygame

from ultrabowl.core.game_state import GameState
from ultrabowl.constants import SCREEN_WIDTH


class HUD:
    """In-game heads-up display showing score, clock, down & distance."""

    def __init__(self):
        self.font_large: pygame.font.Font | None = None
        self.font_medium: pygame.font.Font | None = None
        self.font_small: pygame.font.Font | None = None

    def _ensure_fonts(self) -> None:
        """Initialize fonts if not already done."""
        if not self.font_large:
            self.font_large = pygame.font.Font(None, 48)
            self.font_medium = pygame.font.Font(None, 36)
            self.font_small = pygame.font.Font(None, 28)

    def draw(self, surface: pygame.Surface, gs: GameState, phase_text: str = "") -> None:
        """Draw the HUD."""
        self._ensure_fonts()

        # Score bar at top
        self._draw_scorebar(surface, gs)

        # Down & distance bar at bottom
        self._draw_infobar(surface, gs, phase_text)

    def _draw_scorebar(self, surface: pygame.Surface, gs: GameState) -> None:
        """Draw score bar at top of screen."""
        pygame.draw.rect(surface, (0, 0, 0), (0, 0, SCREEN_WIDTH, 55))

        # Home team (left side)
        home_name = gs.home_team.abbreviation if gs.home_team else "HOME"
        home_color = gs.home_team.primary_color if gs.home_team else (255, 255, 255)

        # Draw team color box
        pygame.draw.rect(surface, home_color, (10, 8, 40, 40))

        home_text = self.font_large.render(f"{home_name}: {gs.home_score}", True, (255, 255, 255))
        surface.blit(home_text, (60, 12))

        # Away team (right side)
        away_name = gs.away_team.abbreviation if gs.away_team else "AWAY"
        away_color = gs.away_team.primary_color if gs.away_team else (255, 255, 255)

        away_text = self.font_large.render(f"{away_name}: {gs.away_score}", True, (255, 255, 255))
        surface.blit(away_text, (SCREEN_WIDTH - 200, 12))

        # Draw team color box
        pygame.draw.rect(surface, away_color, (SCREEN_WIDTH - 50, 8, 40, 40))

        # Quarter and time (center)
        time_mins = int(gs.time_remaining // 60)
        time_secs = int(gs.time_remaining % 60)
        time_str = f"Q{gs.quarter.value}  {time_mins}:{time_secs:02d}"
        time_text = self.font_large.render(time_str, True, (255, 255, 255))
        time_rect = time_text.get_rect(center=(SCREEN_WIDTH // 2, 28))
        surface.blit(time_text, time_rect)

    def _draw_infobar(self, surface: pygame.Surface, gs: GameState, phase_text: str) -> None:
        """Draw info bar at bottom of screen."""
        pygame.draw.rect(surface, (0, 0, 0), (0, 665, SCREEN_WIDTH, 55))

        # Down and distance
        down_str = f"{self._ordinal(gs.down)} & {gs.yards_to_go}"
        down_text = self.font_large.render(down_str, True, (255, 255, 255))
        surface.blit(down_text, (50, 678))

        # Ball position
        yard = gs.ball_position
        if yard > 50:
            pos_str = f"OPP {100 - yard}"
        elif yard == 50:
            pos_str = "50"
        else:
            pos_str = f"OWN {yard}"

        pos_text = self.font_medium.render(pos_str, True, (200, 200, 200))
        surface.blit(pos_text, (220, 682))

        # Possession indicator
        poss_team = gs.home_team if gs.possession == "home" else gs.away_team
        if poss_team:
            poss_color = poss_team.primary_color
            poss_text = self.font_medium.render(f"BALL: {poss_team.abbreviation}", True, poss_color)
            surface.blit(poss_text, (380, 682))

        # Phase text (right side)
        if phase_text:
            phase_surface = self.font_medium.render(phase_text, True, (255, 200, 0))
            surface.blit(phase_surface, (SCREEN_WIDTH - phase_surface.get_width() - 50, 682))

    def _ordinal(self, n: int) -> str:
        """Convert number to ordinal (1st, 2nd, etc)."""
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(n, "th")
        return f"{n}{suffix}"

    def draw_message(self, surface: pygame.Surface, message: str, sub_message: str = "") -> None:
        """Draw a centered message overlay."""
        self._ensure_fonts()

        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, 200), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 260))

        # Main message
        font_big = pygame.font.Font(None, 72)
        text = font_big.render(message, True, (255, 255, 0))
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 330))
        surface.blit(text, text_rect)

        # Sub message
        if sub_message:
            sub_text = self.font_large.render(sub_message, True, (255, 255, 255))
            sub_rect = sub_text.get_rect(center=(SCREEN_WIDTH // 2, 400))
            surface.blit(sub_text, sub_rect)
