"""Pac-Man main entry point.

Accepts CLI arguments and launches the game loop or headless simulations.
"""
import argparse
import sys
from pacman.game import Game


def main() -> None:
    """Entry point for uv run pacman."""
    parser = argparse.ArgumentParser(description="Pac-Man AI - UTCN Project")
    parser.add_argument(
        "--map",
        type=str,
        default="maps/classic.txt",
        help="Path to the map text file (default: maps/classic.txt)",
    )
    parser.add_argument(
        "--tile-size",
        type=int,
        default=24,
        help="Size of each maze tile in pixels (default: 24)",
    )
    args = parser.parse_args()

    game = Game(map_file=args.map, tile_size=args.tile_size)
    game.run()


if __name__ == "__main__":
    main()
