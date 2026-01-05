#!/usr/bin/env python3
"""
Battle Bots Simulator - Entry Point

A turn-based ASCII battle arena where multiple bots fight each other
until only one remains.

Usage:
    python run.py [OPTIONS]

Examples:
    python run.py                      # Run with defaults (4 bots, 10x10 arena)
    python run.py --bots 6             # Run with 6 bots
    python run.py --size 20 --delay 0.5  # 20x20 arena with 0.5s delay
    python run.py --json               # Output JSON summary at end
"""

import argparse
import sys
import json

from src.game import Game, create_game
from src.bot import (
    RandomAI,
    GreedyAI,
    DefensiveAI,
    HunterAI,
    AI_STRATEGIES,
)


def parse_args() -> argparse.Namespace:
    """Parse command line arguments.

    Configures and parses all CLI arguments for the Battle Bots Simulator,
    including bot configuration, arena settings, game mechanics, display
    options, and output formats.

    Returns:
        argparse.Namespace: Parsed command line arguments containing:
            - bots (int): Number of bots to create.
            - ai (list[str] | None): AI strategies to use.
            - size (int): Arena size (NxN).
            - width (int | None): Arena width override.
            - height (int | None): Arena height override.
            - obstacles (int): Number of obstacles.
            - powerups (bool): Whether to enable power-ups.
            - powerup_rate (float): Power-up spawn probability.
            - max_turns (int): Maximum turns before tie.
            - delay (float): Delay between turns in seconds.
            - no_visual (bool): Whether to disable visualization.
            - verbose (bool): Whether to enable verbose output.
            - json (bool): Whether to output JSON summary.
            - seed (int | None): Random seed for reproducibility.
            - health (int): Bot starting health.
            - damage (int): Bot attack damage.
            - range (int): Bot attack range.
    """
    parser = argparse.ArgumentParser(
        description="Battle Bots Simulator - ASCII turn-based battle arena",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                         Run with defaults (4 bots, 10x10 arena)
  %(prog)s --bots 6 --size 15      6 bots in a 15x15 arena
  %(prog)s --delay 0.5 --verbose   0.5s delay between turns, verbose output
  %(prog)s --json --no-visual      JSON output only, no visualization
  %(prog)s --seed 42               Reproducible results with seed

AI Strategies:
  random      Makes random decisions
  greedy      Always attacks or moves to nearest enemy
  defensive   Attacks when possible, maintains distance
  hunter      Targets weakest enemy
        """,
    )
    
    # Bot configuration
    parser.add_argument(
        "-b", "--bots",
        type=int,
        default=4,
        metavar="N",
        help="Number of bots (default: 4)",
    )
    parser.add_argument(
        "--ai",
        type=str,
        nargs="+",
        choices=list(AI_STRATEGIES.keys()),
        default=None,
        metavar="STRATEGY",
        help=f"AI strategies to use (choices: {', '.join(AI_STRATEGIES.keys())})",
    )
    
    # Arena configuration
    parser.add_argument(
        "-s", "--size",
        type=int,
        default=10,
        metavar="N",
        help="Arena size (NxN, default: 10)",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=None,
        metavar="N",
        help="Arena width (overrides --size)",
    )
    parser.add_argument(
        "--height",
        type=int,
        default=None,
        metavar="N",
        help="Arena height (overrides --size)",
    )
    parser.add_argument(
        "--obstacles",
        type=int,
        default=0,
        metavar="N",
        help="Number of obstacles to place (default: 0)",
    )
    
    # Game mechanics
    parser.add_argument(
        "--powerups",
        action="store_true",
        help="Enable power-up spawning",
    )
    parser.add_argument(
        "--powerup-rate",
        type=float,
        default=0.1,
        metavar="P",
        help="Power-up spawn probability per turn (default: 0.1)",
    )
    parser.add_argument(
        "--max-turns",
        type=int,
        default=1000,
        metavar="N",
        help="Maximum turns before tie (default: 1000)",
    )
    
    # Display options
    parser.add_argument(
        "-d", "--delay",
        type=float,
        default=0.0,
        metavar="SECONDS",
        help="Delay between turns in seconds (default: 0)",
    )
    parser.add_argument(
        "--no-visual",
        action="store_true",
        help="Disable arena visualization",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output",
    )
    
    # Output options
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output game summary as JSON",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        metavar="N",
        help="Random seed for reproducibility",
    )
    
    # Bot stats
    parser.add_argument(
        "--health",
        type=int,
        default=100,
        metavar="N",
        help="Bot starting health (default: 100)",
    )
    parser.add_argument(
        "--damage",
        type=int,
        default=20,
        metavar="N",
        help="Bot attack damage (default: 20)",
    )
    parser.add_argument(
        "--range",
        type=int,
        default=1,
        metavar="N",
        help="Bot attack range (default: 1)",
    )
    
    return parser.parse_args()


def main() -> int:
    """Main entry point for the Battle Bots Simulator.

    Parses command line arguments, initializes the game with the specified
    configuration, adds bots with their AI strategies, and runs the game
    simulation.

    Returns:
        int: Exit code. 0 for success, 1 for error or user interruption.

    Raises:
        KeyboardInterrupt: Caught and handled when user interrupts the game.
        Exception: Caught and handled for any other runtime errors.
    """
    args = parse_args()
    
    # Determine arena size
    width = args.width if args.width else args.size
    height = args.height if args.height else args.size
    
    # Create AI strategies
    ai_strategies = None
    if args.ai:
        ai_strategies = [AI_STRATEGIES[name]() for name in args.ai]
    
    # Create game
    game = Game(
        arena_width=width,
        arena_height=height,
        turn_delay=args.delay,
        max_turns=args.max_turns,
        visualize=not args.no_visual,
        verbose=args.verbose,
        enable_powerups=args.powerups,
        powerup_spawn_rate=args.powerup_rate,
        obstacle_count=args.obstacles,
        seed=args.seed,
    )
    
    # Add bots
    default_ai = [RandomAI(), GreedyAI(), DefensiveAI(), HunterAI()]
    strategies = ai_strategies or default_ai
    
    for i in range(args.bots):
        ai = strategies[i % len(strategies)]
        game.add_bot(
            health=args.health,
            attack_damage=args.damage,
            attack_range=args.range,
            ai_strategy=ai,
        )
    
    # Run game
    try:
        summary = game.run()
        
        if args.json:
            print(game.reporter.to_json(summary))
        
        return 0
        
    except KeyboardInterrupt:
        print("\nGame interrupted by user.")
        return 1
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
