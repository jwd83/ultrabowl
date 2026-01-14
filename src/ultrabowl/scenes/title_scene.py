"""Title screen scene."""

import pygame

from ultrabowl.scenes.base_scene import Scene
from ultrabowl.constants import SCREEN_WIDTH, SCREEN_HEIGHT


class TitleScene(Scene):
    """Title screen with logo and 'Press Start' prompt."""

    # Colors
    BG_COLOR = (20, 20, 60)  # Dark blue
    TITLE_COLOR = (255, 200, 50)  # Gold
    SUBTITLE_COLOR = (200, 200, 200)
    PROMPT_COLOR = (255, 255, 255)

    def __init__(self, scene_manager):
        super().__init__(scene_manager)
        self.blink_timer = 0.0
        self.show_prompt = True

    def handle_event(self, event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.switch_to("team_select")

    def update(self, dt: float) -> None:
        # Blink "Press Start" text
        self.blink_timer += dt
        if self.blink_timer >= 0.5:
            self.blink_timer = 0.0
            self.show_prompt = not self.show_prompt

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(self.BG_COLOR)

        # Draw title
        font_large = pygame.font.Font(None, 120)
        title = font_large.render("ULTRABOWL", True, self.TITLE_COLOR)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 280))
        surface.blit(title, title_rect)

        # Draw subtitle
        font_med = pygame.font.Font(None, 40)
        subtitle = font_med.render("A Tecmo-Style Football Game", True, self.SUBTITLE_COLOR)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 360))
        surface.blit(subtitle, subtitle_rect)

        # Draw "Press Start" (blinking)
        if self.show_prompt:
            font_prompt = pygame.font.Font(None, 50)
            prompt = font_prompt.render("PRESS START", True, self.PROMPT_COLOR)
            prompt_rect = prompt.get_rect(center=(SCREEN_WIDTH // 2, 500))
            surface.blit(prompt, prompt_rect)

        # Draw controls hint
        font_small = pygame.font.Font(None, 28)
        controls = font_small.render("Controls: Arrows=Move  Space=Action A  Shift=Action B  Ctrl=Turbo", True, self.SUBTITLE_COLOR)
        controls_rect = controls.get_rect(center=(SCREEN_WIDTH // 2, 650))
        surface.blit(controls, controls_rect)
