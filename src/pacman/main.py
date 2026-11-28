"""Pac-Man main entry point.

Accepts CLI arguments and launches the game loop or headless simulations.
"""
import argparse
from pacman import config
from pacman.headless import run_headless_game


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
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run autonomous simulation(s) without Pygame window",
    )
    parser.add_argument(
        "--ai",
        action="store_true",
        help="Start GUI mode with autonomous Pac-Man AI enabled",
    )
    parser.add_argument(
        "--agent",
        type=str,
        default="reflex",
        choices=["reflex", "minimax", "alphabeta"],
        help="Autonomous Pac-Man controller (default: reflex)",
    )
    parser.add_argument(
        "--depth",
        type=int,
        default=config.DEFAULT_SEARCH_DEPTH,
        help=f"Search depth for Minimax/AlphaBeta (default: {config.DEFAULT_SEARCH_DEPTH})",
    )
    parser.add_argument(
        "--radius",
        type=int,
        default=config.DEFAULT_SENSING_RADIUS,
        help=f"Manhattan sensing radius (default: {config.DEFAULT_SENSING_RADIUS})",
    )
    parser.add_argument(
        "--ghost-algo",
        type=str,
        default=None,
        choices=["astar", "bfs", "dfs", "greedy"],
        help="Ghost pathfinding algorithm",
    )
    parser.add_argument(
        "--games",
        type=int,
        default=1,
        help="Number of games to run in --headless mode (default: 1)",
    )
    args = parser.parse_args()

    if args.headless:
        games = max(1, int(args.games))
        for idx in range(games):
            res = run_headless_game(
                map_file=args.map,
                agent_type=args.agent,
                depth=args.depth,
                radius=args.radius,
                ghost_algo=args.ghost_algo,
            )
            print(
                f"Game {idx + 1}/{games} [{args.agent.upper()}]: "
                f"Won={res['won']} | Score={res['score']} | "
                f"Time={res['clock']:.1f}s | Avg Nodes={res['avg_expanded']:.1f} | "
                f"Avg Time={res['avg_time_ms']:.2f}ms"
            )
        return

    from pacman.game import Game

    game = Game(
        map_file=args.map,
        tile_size=args.tile_size,
        ai_mode=args.ai,
        agent_name=args.agent,
        search_depth=args.depth,
        sensing_radius=args.radius,
        ghost_algo=args.ghost_algo,
    )
    game.run()


if __name__ == "__main__":
    main()
