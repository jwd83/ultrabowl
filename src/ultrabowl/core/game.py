"""Main game class with game loop."""

import pygame

from ultrabowl.constants import SCREEN_WIDTH, SCREEN_HEIGHT, FPS
from ultrabowl.core.scene_manager import SceneManager
from ultrabowl.scenes.title_scene import TitleScene
from ultrabowl.scenes.team_select_scene import TeamSelectScene
from ultrabowl.scenes.play_select_scene import PlaySelectScene
from ultrabowl.scenes.gameplay_scene import GameplayScene


class Game:
    """Main game class with game loop."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("UltraBowl")

        self.clock = pygame.time.Clock()
        self.running = True

        # Initialize scene manager
        self.scene_manager = SceneManager(self.screen)
        self._register_scenes()
        self.scene_manager.switch_to("title")

    def _register_scenes(self) -> None:
        """Register all game scenes."""
        self.scene_manager.register("title", TitleScene)
        self.scene_manager.register("team_select", TeamSelectScene)
        self.scene_manager.register("play_select", PlaySelectScene)
        self.scene_manager.register("gameplay", GameplayScene)

    def run(self) -> None:
        """Main game loop."""
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0  # Delta time in seconds

            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.scene_manager.handle_event(event)

            # Update
            self.scene_manager.update(dt)

            # Draw
            self.scene_manager.draw()
            pygame.display.flip()

        pygame.quit()
