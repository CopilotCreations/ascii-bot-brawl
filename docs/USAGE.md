# Battle Bots Simulator - User Guide

## Table of Contents

1. [Introduction](#introduction)
2. [Installation](#installation)
3. [Quick Start](#quick-start)
4. [Command Line Options](#command-line-options)
5. [Understanding the Display](#understanding-the-display)
6. [AI Strategies](#ai-strategies)
7. [Game Mechanics](#game-mechanics)
8. [Examples](#examples)
9. [Troubleshooting](#troubleshooting)

---

## Introduction

Battle Bots Simulator is a turn-based ASCII battle arena game where multiple AI-controlled bots fight each other until only one remains. The game runs entirely in the terminal, displaying the arena using ASCII graphics.

### Features

- **Configurable Arena**: Set custom arena sizes and add obstacles
- **Multiple AI Types**: Choose from Random, Greedy, Defensive, and Hunter strategies
- **Power-ups**: Optional health, damage, and range power-ups
- **Detailed Statistics**: Track damage dealt, kills, moves, and more
- **JSON Output**: Export game results for analysis
- **Reproducible Results**: Use seeds for deterministic gameplay

---

## Installation

### Requirements

- Python 3.9 or higher
- No external dependencies required (pure Python standard library)

### Setup

1. Clone or download the project:
   ```bash
   cd projects/ascii-bot-brawl
   ```

2. (Optional) Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. (Optional) Install development dependencies for testing:
   ```bash
   pip install -r requirements.txt
   ```

4. Verify installation:
   ```bash
   python run.py --help
   ```

---

## Quick Start

### Run a Default Game

```bash
python run.py
```

This starts a game with:
- 4 bots
- 10x10 arena
- Mixed AI strategies
- Real-time visualization

### Run a Quick Test Game

```bash
python run.py --bots 2 --size 5 --delay 0.5
```

This creates a smaller game with a delay between turns for easier viewing.

---

## Command Line Options

### Bot Configuration

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--bots N` | `-b N` | Number of bots | 4 |
| `--ai STRATEGY [...]` | | AI strategies to use | Mixed |
| `--health N` | | Starting health per bot | 100 |
| `--damage N` | | Attack damage per bot | 20 |
| `--range N` | | Attack range per bot | 1 |

### Arena Configuration

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--size N` | `-s N` | Arena size (NxN) | 10 |
| `--width N` | | Arena width (overrides size) | - |
| `--height N` | | Arena height (overrides size) | - |
| `--obstacles N` | | Number of obstacles | 0 |

### Game Mechanics

| Option | Description | Default |
|--------|-------------|---------|
| `--powerups` | Enable power-up spawning | Off |
| `--powerup-rate P` | Power-up spawn probability per turn | 0.1 |
| `--max-turns N` | Maximum turns before tie | 1000 |

### Display Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--delay SECONDS` | `-d SECONDS` | Delay between turns | 0 |
| `--no-visual` | | Disable arena display | On |
| `--verbose` | `-v` | Show detailed logs | Off |

### Output Options

| Option | Description | Default |
|--------|-------------|---------|
| `--json` | Output results as JSON | Off |
| `--seed N` | Random seed for reproducibility | Random |

---

## Understanding the Display

### Arena Symbols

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
```

| Symbol | Meaning |
|--------|---------|
| `.` | Empty cell |
| `^` | Bot facing up |
| `v` | Bot facing down |
| `<` | Bot facing left |
| `>` | Bot facing right |
| `#` | Obstacle |
| `+` | Health power-up |
| `!` | Damage power-up |
| `*` | Range power-up |

### Legend

Each game displays a legend showing:
- Bot symbols and their names
- Current health/max health
- Status (ALIVE/DEAD)

---

## AI Strategies

### Random AI

Makes random decisions each turn. May move in any direction, attack randomly, or wait.

**Best for**: Unpredictable gameplay, testing

```bash
python run.py --ai random random random random
```

### Greedy AI

Always attacks the nearest enemy if in range, otherwise moves toward them.

**Best for**: Aggressive gameplay

```bash
python run.py --ai greedy greedy
```

### Defensive AI

Attacks enemies in range (prioritizing weakest), maintains preferred distance from enemies.

**Best for**: Survival-focused gameplay

```bash
python run.py --ai defensive defensive
```

### Hunter AI

Specifically targets the weakest enemy on the field.

**Best for**: Eliminating weakened opponents

```bash
python run.py --ai hunter hunter
```

### Mixed Strategies

Use different strategies for different bots:

```bash
python run.py --bots 4 --ai greedy defensive hunter random
```

---

## Game Mechanics

### Turn Order

1. **Decision Phase**: All bots decide their actions simultaneously
2. **Movement Phase**: All movement actions are resolved
3. **Attack Phase**: All attack actions are resolved
4. **Cleanup Phase**: Dead bots are removed, power-ups spawn

### Combat

- Bots can attack enemies within their attack range
- Attack range is measured using Manhattan distance
- Attacks deal damage equal to the bot's attack damage value
- When health reaches 0, the bot is eliminated

### Movement

- Bots can move one cell per turn (up, down, left, or right)
- Movement is blocked by arena boundaries, other bots, and obstacles
- Moving onto a power-up collects it automatically

### Power-ups

| Type | Symbol | Effect |
|------|--------|--------|
| Health | `+` | Restores 25 HP (up to max) |
| Damage | `!` | Increases attack damage by 10 |
| Range | `*` | Increases attack range by 1 |

### Victory Conditions

- **Winner**: Last bot standing
- **Tie**: Multiple bots alive when max turns reached, or simultaneous elimination

---

## Examples

### Beginner: Watch a Simple Game

```bash
python run.py --bots 2 --size 5 --delay 1 -v
```

### Intermediate: Large Battle

```bash
python run.py --bots 8 --size 20 --delay 0.2 --obstacles 10
```

### Advanced: Analysis Mode

```bash
python run.py --bots 4 --size 10 --no-visual --json --seed 42 > results.json
```

### Tournament: Reproducible Match

```bash
python run.py --bots 4 --ai greedy hunter defensive random --seed 12345 --no-visual
```

### Full Features

```bash
python run.py \
  --bots 6 \
  --size 15 \
  --obstacles 8 \
  --powerups \
  --powerup-rate 0.2 \
  --delay 0.3 \
  --health 150 \
  --damage 25 \
  --range 2
```

---

## Troubleshooting

### Game Runs Too Fast

Add a delay between turns:
```bash
python run.py --delay 0.5
```

### Arena Too Small for Bots

Increase arena size or reduce bot count:
```bash
python run.py --bots 10 --size 20
```

### Want Reproducible Results

Use a seed:
```bash
python run.py --seed 42
```

### Import Errors

Ensure you're running from the project root directory:
```bash
cd projects/ascii-bot-brawl
python run.py
```

### Performance Issues

Disable visualization for faster execution:
```bash
python run.py --no-visual
```

---

## Programmatic Usage

You can also use the simulator as a library:

```python
from src.game import Game, create_game
from src.bot import GreedyAI, HunterAI

# Quick start
game = create_game(bot_count=4, arena_size=10)
summary = game.run()
print(f"Winner: {summary.winner}")

# Custom configuration
game = Game(
    arena_width=15,
    arena_height=15,
    visualize=False,
    enable_powerups=True,
)
game.add_bot(name="Attacker", ai_strategy=GreedyAI())
game.add_bot(name="Survivor", ai_strategy=HunterAI())
summary = game.run()
```

---

## Next Steps

- Read [ARCHITECTURE.md](ARCHITECTURE.md) for technical details
- Check [SUGGESTIONS.md](SUGGESTIONS.md) for enhancement ideas
- Run tests with `pytest tests/ -v`
