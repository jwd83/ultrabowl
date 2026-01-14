"""Entry point for UltraBowl."""

from ultrabowl.core.game import Game


def main():
    """Entry point for UltraBowl."""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
