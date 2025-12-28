# Battle Bots Simulator 🤖⚔️

A turn-based ASCII battle arena game where AI-controlled bots fight each other until only one remains.

[![CI/CD](https://github.com/agorevski/CopilotCreations/actions/workflows/ci.yml/badge.svg)](https://github.com/agorevski/CopilotCreations/actions/workflows/ci.yml)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Features

- 🎮 **Turn-based combat** - Strategic battles with move and attack phases
- 🤖 **Multiple AI strategies** - Random, Greedy, Defensive, and Hunter AIs
- 🎯 **Configurable arenas** - Custom sizes, obstacles, and power-ups
- 📊 **Detailed statistics** - Track damage, kills, moves, and more
- 🔄 **Reproducible results** - Seed-based random generation
- 📝 **JSON export** - Analyze game results programmatically

## Quick Start

```bash
# Run with defaults (4 bots, 10x10 arena)
python run.py

# Custom game
python run.py --bots 6 --size 15 --delay 0.5

# Fast simulation with JSON output
python run.py --bots 4 --no-visual --json --seed 42
```

## Sample Output

```
+---------------------+
| . . . . . . . . . . |
| . . . # . . . . . . |
| . . . . . ^ . . . . |
| . . v . . . . . . . |
| . . . . . . > . . . |
| . . . . . . . . . . |
| . . < . . . . . + . |
| . . . . . . . . . . |
+---------------------+

Legend:
  ^ = Alpha (HP: 80/100) [ALIVE]
  v = Bravo (HP: 60/100) [ALIVE]
  > = Charlie (HP: 100/100) [ALIVE]
  < = Delta (HP: 40/100) [ALIVE]
```

## Installation

### Requirements
- Python 3.9 or higher
- No external dependencies (pure Python standard library)

### Setup

```bash
# Clone/navigate to project
cd projects/ascii-bot-brawl

# (Optional) Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# (Optional) Install dev dependencies for testing
pip install -r requirements.txt
```

## Usage

### Command Line Options

```
usage: run.py [-h] [-b N] [--ai STRATEGY ...] [-s N] [-d SECONDS] [--json]

Battle Bots Simulator - ASCII turn-based battle arena

Bot Configuration:
  -b, --bots N          Number of bots (default: 4)
  --ai STRATEGY         AI strategies: random, greedy, defensive, hunter
  --health N            Starting health (default: 100)
  --damage N            Attack damage (default: 20)
  --range N             Attack range (default: 1)

Arena Configuration:
  -s, --size N          Arena size NxN (default: 10)
  --obstacles N         Number of obstacles (default: 0)
  --powerups            Enable power-ups

Game Options:
  -d, --delay SECONDS   Delay between turns (default: 0)
  --max-turns N         Max turns before tie (default: 1000)
  --no-visual           Disable visualization
  --json                Output results as JSON
  --seed N              Random seed for reproducibility
```

### Examples

```bash
# Watch a slow, detailed game
python run.py --bots 2 --size 5 --delay 1 -v

# Large battle with obstacles
python run.py --bots 8 --size 20 --obstacles 10

# Tournament-style: greedy vs hunter
python run.py --bots 2 --ai greedy hunter --seed 12345

# Full features
python run.py --bots 6 --size 15 --obstacles 8 --powerups --delay 0.3
```

### As a Library

```python
from src.game import Game, create_game
from src.bot import GreedyAI, HunterAI

# Quick start
game = create_game(bot_count=4, arena_size=10)
summary = game.run()
print(f"Winner: {summary.winner}")

# Custom configuration
game = Game(arena_width=15, arena_height=15, visualize=False)
game.add_bot(name="Attacker", ai_strategy=GreedyAI())
game.add_bot(name="Survivor", ai_strategy=HunterAI())
summary = game.run()
```

## AI Strategies

| Strategy | Behavior |
|----------|----------|
| **Random** | Makes random decisions each turn |
| **Greedy** | Always attacks nearest enemy or moves toward them |
| **Defensive** | Attacks when possible, maintains safe distance |
| **Hunter** | Specifically targets the weakest enemy |

## Project Structure

```
ascii-bot-brawl/
├── run.py              # CLI entry point
├── requirements.txt    # Dependencies
├── src/                # Source code
│   ├── bot.py          # Bot class and AI strategies
│   ├── arena.py        # Arena and game mechanics
│   ├── game.py         # Main game loop
│   ├── reporter.py     # Logging and statistics
│   └── utils.py        # Helper functions
├── tests/              # Unit tests
├── docs/               # Documentation
│   ├── USAGE.md        # User guide
│   ├── ARCHITECTURE.md # Technical details
│   └── SUGGESTIONS.md  # Enhancement ideas
└── .github/workflows/  # CI/CD pipeline
```

## Testing

```bash
# Run all tests
pytest tests/ -v

# With coverage report
pytest tests/ -v --cov=src --cov-report=term-missing

# Specific module
pytest tests/test_bot.py -v
```

## Documentation

- [User Guide](docs/USAGE.md) - Complete usage instructions
- [Architecture](docs/ARCHITECTURE.md) - Technical design and code structure
- [Suggestions](docs/SUGGESTIONS.md) - Ideas for enhancements

## Contributing

1. Fork the repository
2. Create a feature branch
3. Write tests for new features
4. Ensure all tests pass
5. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Acknowledgments

Built with Python's standard library. No external dependencies required.

---

**Have fun battling! 🤖⚔️🤖**
