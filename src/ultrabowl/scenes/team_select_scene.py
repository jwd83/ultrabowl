"""Team selection scene."""

import random
import pygame

from ultrabowl.scenes.base_scene import Scene
from ultrabowl.data.teams import TEAMS
from ultrabowl.constants import SCREEN_WIDTH, SCREEN_HEIGHT


class TeamSelectScene(Scene):
    """Team selection screen."""

    # Layout
    ITEMS_PER_COLUMN = 6
    COLUMN_WIDTH = 350

    # Colors
    BG_COLOR = (30, 30, 30)
    HEADER_COLOR = (255, 255, 255)
    HINT_COLOR = (150, 150, 150)

    def __init__(self, scene_manager):
        super().__init__(scene_manager)
        self.selected_index = 0
        self.teams = TEAMS

    def handle_event(self, event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_index = (self.selected_index - 1) % len(self.teams)
            elif event.key == pygame.K_DOWN:
                self.selected_index = (self.selected_index + 1) % len(self.teams)
            elif event.key == pygame.K_LEFT:
                self.selected_index = (self.selected_index - self.ITEMS_PER_COLUMN) % len(self.teams)
            elif event.key == pygame.K_RIGHT:
                self.selected_index = (self.selected_index + self.ITEMS_PER_COLUMN) % len(self.teams)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._select_team()
            elif event.key == pygame.K_ESCAPE:
                self.switch_to("title")

    def _select_team(self) -> None:
        """Confirm team selection."""
        selected_team = self.teams[self.selected_index]
        self.scene_manager.game_state.home_team = selected_team

        # Assign random CPU team (different from player's)
        available = [t for i, t in enumerate(self.teams) if i != self.selected_index]
        cpu_team = random.choice(available)
        self.scene_manager.game_state.away_team = cpu_team

        # Set up initial game state
        self.scene_manager.game_state.setup_kickoff("away")  # CPU kicks to start

        self.switch_to("play_select")

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(self.BG_COLOR)

        # Header
        font_header = pygame.font.Font(None, 60)
        header = font_header.render("SELECT YOUR TEAM", True, self.HEADER_COLOR)
        surface.blit(header, header.get_rect(center=(SCREEN_WIDTH // 2, 50)))

        # Draw team list
        font = pygame.font.Font(None, 36)
        start_x = 180
        start_y = 120

        for i, team in enumerate(self.teams):
            col = i // self.ITEMS_PER_COLUMN
            row = i % self.ITEMS_PER_COLUMN

            x = start_x + col * self.COLUMN_WIDTH
            y = start_y + row * 70

            # Highlight selected
            if i == self.selected_index:
                pygame.draw.rect(surface, team.primary_color, (x - 10, y - 5, 330, 55))
                pygame.draw.rect(surface, (255, 255, 255), (x - 10, y - 5, 330, 55), 3)
                text_color = (255, 255, 255)
            else:
                text_color = team.primary_color

            # Team color indicator (primary + secondary)
            pygame.draw.rect(surface, team.primary_color, (x, y, 40, 40))
            pygame.draw.rect(surface, team.secondary_color, (x + 10, y + 10, 20, 20))
            pygame.draw.rect(surface, (0, 0, 0), (x, y, 40, 40), 2)

            # Team name
            text = font.render(f"{team.abbreviation} - {team.name}", True, text_color)
            surface.blit(text, (x + 55, y + 8))

        # Instructions
        font_hint = pygame.font.Font(None, 30)
        hint = font_hint.render("Arrow Keys to Select, Enter to Confirm, Escape to Go Back", True, self.HINT_COLOR)
        surface.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40)))

        # Show selected team preview
        selected = self.teams[self.selected_index]
        preview_y = SCREEN_HEIGHT - 120

        font_preview = pygame.font.Font(None, 48)
        preview_text = font_preview.render(f"Selected: {selected.name}", True, selected.primary_color)
        surface.blit(preview_text, preview_text.get_rect(center=(SCREEN_WIDTH // 2, preview_y)))
