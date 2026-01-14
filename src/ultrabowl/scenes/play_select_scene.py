"""Play selection scene."""

import random
import pygame

from ultrabowl.scenes.base_scene import Scene
from ultrabowl.data.plays import OFFENSIVE_PLAYS, DEFENSIVE_PLAYS
from ultrabowl.constants import SCREEN_WIDTH, SCREEN_HEIGHT


class PlaySelectScene(Scene):
    """Play calling screen - 4 plays like original Tecmo Bowl."""

    # Colors
    BG_COLOR = (0, 60, 0)  # Dark green (field-like)
    HEADER_COLOR = (255, 255, 255)
    INFO_COLOR = (255, 255, 255)
    SELECTED_COLOR = (255, 200, 0)
    HINT_COLOR = (200, 200, 200)

    def __init__(self, scene_manager):
        super().__init__(scene_manager)
        self.selected_play = 0
        self.plays: list[str] = []

    def enter(self, data=None) -> None:
        """Get plays for selected team."""
        team = self.scene_manager.game_state.home_team
        if team and team.plays:
            self.plays = team.plays[:4]  # Max 4 plays
        else:
            self.plays = list(OFFENSIVE_PLAYS.keys())[:4]
        self.selected_play = 0

    def handle_event(self, event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_play = (self.selected_play - 1) % len(self.plays)
            elif event.key == pygame.K_DOWN:
                self.selected_play = (self.selected_play + 1) % len(self.plays)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._select_play()
            elif event.key == pygame.K_ESCAPE:
                self.switch_to("team_select")

    def _select_play(self) -> None:
        """Confirm play selection."""
        gs = self.scene_manager.game_state
        gs.offensive_play = self.plays[self.selected_play]

        # CPU randomly selects defensive play
        gs.defensive_play = random.choice(list(DEFENSIVE_PLAYS.keys()))

        self.switch_to("gameplay")

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(self.BG_COLOR)

        gs = self.scene_manager.game_state

        # Draw scoreboard at top
        self._draw_scoreboard(surface, gs)

        # Draw game situation
        font_info = pygame.font.Font(None, 50)
        down_text = f"{self._ordinal(gs.down)} & {gs.yards_to_go}"
        down_surface = font_info.render(down_text, True, self.INFO_COLOR)
        surface.blit(down_surface, (80, 100))

        # Ball position
        yard = gs.ball_position
        if yard > 50:
            pos_str = f"OPP {100 - yard}"
        elif yard == 50:
            pos_str = "MIDFIELD"
        else:
            pos_str = f"OWN {yard}"

        pos_surface = font_info.render(pos_str, True, self.INFO_COLOR)
        surface.blit(pos_surface, (80, 150))

        # Draw play selection header
        font_header = pygame.font.Font(None, 48)
        header = font_header.render("SELECT YOUR PLAY", True, self.HEADER_COLOR)
        surface.blit(header, header.get_rect(center=(SCREEN_WIDTH // 2, 230)))

        # Draw play options
        font_play = pygame.font.Font(None, 56)
        font_desc = pygame.font.Font(None, 28)

        for i, play_name in enumerate(self.plays):
            y = 290 + i * 90

            # Get play description
            play_def = OFFENSIVE_PLAYS.get(play_name)
            desc = play_def.description if play_def else ""

            if i == self.selected_play:
                # Selected play - highlight box
                pygame.draw.rect(surface, self.SELECTED_COLOR, (250, y - 10, 780, 75))
                pygame.draw.rect(surface, (255, 255, 255), (250, y - 10, 780, 75), 3)
                text_color = (0, 0, 0)
                desc_color = (50, 50, 50)
            else:
                text_color = self.INFO_COLOR
                desc_color = self.HINT_COLOR

            # Play number and name
            text = font_play.render(f"{i + 1}. {play_name}", True, text_color)
            surface.blit(text, (280, y))

            # Description
            desc_surface = font_desc.render(desc, True, desc_color)
            surface.blit(desc_surface, (280, y + 40))

        # Instructions
        font_hint = pygame.font.Font(None, 30)
        hint = font_hint.render("UP/DOWN to Select, Enter to Confirm", True, self.HINT_COLOR)
        surface.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40)))

    def _draw_scoreboard(self, surface: pygame.Surface, gs) -> None:
        """Draw score bar at top."""
        pygame.draw.rect(surface, (0, 0, 0), (0, 0, SCREEN_WIDTH, 60))

        font = pygame.font.Font(None, 48)

        # Home team
        home_name = gs.home_team.abbreviation if gs.home_team else "HOME"
        home_color = gs.home_team.primary_color if gs.home_team else (255, 255, 255)
        home_text = font.render(f"{home_name}: {gs.home_score}", True, home_color)
        surface.blit(home_text, (50, 12))

        # Away team
        away_name = gs.away_team.abbreviation if gs.away_team else "AWAY"
        away_color = gs.away_team.primary_color if gs.away_team else (255, 255, 255)
        away_text = font.render(f"{away_name}: {gs.away_score}", True, away_color)
        surface.blit(away_text, (SCREEN_WIDTH - 200, 12))

        # Quarter and time
        time_mins = int(gs.time_remaining // 60)
        time_secs = int(gs.time_remaining % 60)
        time_str = f"Q{gs.quarter.value} {time_mins}:{time_secs:02d}"
        time_text = font.render(time_str, True, (255, 255, 255))
        surface.blit(time_text, time_text.get_rect(center=(SCREEN_WIDTH // 2, 30)))

    def _ordinal(self, n: int) -> str:
        """Convert number to ordinal (1st, 2nd, etc)."""
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(n, "th")
        return f"{n}{suffix}"
