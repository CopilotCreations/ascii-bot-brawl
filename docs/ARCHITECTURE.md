# Battle Bots Simulator - Architecture

## Table of Contents

1. [Overview](#overview)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Data Flow](#data-flow)
5. [Class Diagrams](#class-diagrams)
6. [Design Patterns](#design-patterns)
7. [Extensibility](#extensibility)
8. [Testing Strategy](#testing-strategy)

---

## Overview

Battle Bots Simulator follows a modular, object-oriented architecture designed for:

- **Extensibility**: Easy to add new AI strategies, bot types, and game mechanics
- **Testability**: Clear separation of concerns enables comprehensive unit testing
- **Maintainability**: Well-defined interfaces between components
- **Simplicity**: Pure Python with no external dependencies

### Design Principles

1. **Single Responsibility**: Each module handles one aspect of the game
2. **Open/Closed**: Open for extension (new AI strategies), closed for modification
3. **Dependency Inversion**: High-level modules don't depend on low-level details
4. **Composition over Inheritance**: AI strategies are pluggable via composition

---

## Project Structure

```
ascii-bot-brawl/
├── run.py                  # Application entry point (CLI)
├── requirements.txt        # Python dependencies
├── .env.example            # Environment configuration example
├── .gitignore              # Git ignore patterns
│
├── src/                    # Source code
│   ├── __init__.py         # Package initialization
│   ├── bot.py              # Bot class and AI strategies
│   ├── arena.py            # Arena class and game mechanics
│   ├── game.py             # Main game loop controller
│   ├── reporter.py         # Logging and summary generation
│   └── utils.py            # Helper functions and utilities
│
├── tests/                  # Test suite
│   ├── __init__.py
│   ├── test_bot.py         # Bot and AI strategy tests
│   ├── test_arena.py       # Arena mechanics tests
│   ├── test_game.py        # Game integration tests
│   ├── test_reporter.py    # Reporter tests
│   └── test_utils.py       # Utility function tests
│
├── docs/                   # Documentation
│   ├── ARCHITECTURE.md     # This file
│   ├── USAGE.md            # User guide
│   └── SUGGESTIONS.md      # Enhancement ideas
│
└── .github/workflows/      # CI/CD
    └── ci.yml              # GitHub Actions workflow
```

---

## Core Components

### 1. Utils Module (`src/utils.py`)

Provides fundamental utilities used throughout the application.

**Key Elements:**
- `Direction` enum: Cardinal directions (UP, DOWN, LEFT, RIGHT)
- `DIRECTION_VECTORS`: Maps directions to (dx, dy) tuples
- `DIRECTION_SYMBOLS`: Maps directions to ASCII characters (^, v, <, >)
- Distance functions: `manhattan_distance()`, `euclidean_distance()`
- Position helpers: `is_valid_position()`, `get_adjacent_positions()`
- `direction_to_target()`: Pathfinding helper

### 2. Bot Module (`src/bot.py`)

Defines bots and their AI strategies.

**Key Classes:**

```python
@dataclass
class Action:
    """Represents an action a bot can take."""
    action_type: str  # "move", "attack", "special", "wait"
    direction: Optional[Direction]
    target: Optional[Tuple[int, int]]
    special_type: Optional[str]

class Bot:
    """Represents a battle bot in the arena."""
    - name, health, position, facing
    - attack_range, attack_damage
    - ai_strategy: AIStrategy
    - Statistics tracking

class AIStrategy(ABC):
    """Abstract base class for AI strategies."""
    @abstractmethod
    def decide(self, game_state: GameState) -> Action

class RandomAI(AIStrategy): ...
class GreedyAI(AIStrategy): ...
class DefensiveAI(AIStrategy): ...
class HunterAI(AIStrategy): ...
```

### 3. Arena Module (`src/arena.py`)

Manages the game arena and spatial mechanics.

**Key Classes:**

```python
@dataclass
class Obstacle:
    position: Tuple[int, int]
    symbol: str
    destructible: bool
    health: int

@dataclass
class PowerUp:
    position: Tuple[int, int]
    powerup_type: str
    value: int
    symbol: str

class Arena:
    """The battle arena where bots fight."""
    - Grid management
    - Bot placement and movement
    - Attack processing
    - Power-up handling
    - ASCII rendering
```

### 4. Game Module (`src/game.py`)

Controls the main game loop and orchestrates all components.

**Key Classes:**

```python
class Game:
    """Main game controller."""
    - Arena management
    - Turn execution
    - Win condition checking
    - Configuration handling
    
def create_game(...) -> Game:
    """Factory function for quick game creation."""
```

### 5. Reporter Module (`src/reporter.py`)

Handles logging, statistics, and output generation.

**Key Classes:**

```python
@dataclass
class TurnEvent:
    """Represents an event during a turn."""

@dataclass
class BotStats:
    """Statistics for a single bot."""

@dataclass
class GameSummary:
    """Summary of the completed game."""

class Reporter:
    """Handles logging and reporting."""
    - Event logging
    - Summary generation
    - JSON export
    - Log formatting
```

---

## Data Flow

### Game Initialization

```
CLI Arguments
    │
    ▼
┌─────────┐
│  Game   │ ◄─── Configuration
└────┬────┘
     │
     ▼
┌─────────┐     ┌─────────┐
│  Arena  │ ◄───│  Bots   │
└────┬────┘     └────┬────┘
     │               │
     ▼               ▼
┌─────────┐     ┌─────────┐
│Obstacles│     │   AI    │
│PowerUps │     │Strategy │
└─────────┘     └─────────┘
```

### Turn Execution Flow

```
┌──────────────────────────────────────────┐
│              Turn Start                   │
└──────────────────┬───────────────────────┘
                   │
                   ▼
    ┌──────────────────────────┐
    │  Collect Bot Decisions    │
    │  (Each bot gets GameState)│
    └──────────────┬───────────┘
                   │
         ┌─────────┴─────────┐
         ▼                   ▼
    ┌──────────┐       ┌──────────┐
    │  Moves   │       │ Attacks  │
    │ (Phase 1)│       │ (Phase 2)│
    └────┬─────┘       └────┬─────┘
         │                   │
         ▼                   ▼
    ┌──────────┐       ┌──────────┐
    │ Power-up │       │  Damage  │
    │Collection│       │  Apply   │
    └────┬─────┘       └────┬─────┘
         │                   │
         └─────────┬─────────┘
                   │
                   ▼
    ┌──────────────────────────┐
    │    Check Deaths/Win      │
    └──────────────┬───────────┘
                   │
                   ▼
    ┌──────────────────────────┐
    │   Spawn Power-ups (opt)  │
    └──────────────┬───────────┘
                   │
                   ▼
    ┌──────────────────────────┐
    │     Render Arena         │
    └──────────────────────────┘
```

### AI Decision Flow

```
┌──────────────────┐
│    GameState     │
│  ┌────────────┐  │
│  │current_bot │  │
│  │other_bots  │  │
│  │arena_size  │  │
│  │obstacles   │  │
│  │powerups    │  │
│  └────────────┘  │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│   AI Strategy    │
│   .decide()      │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│     Action       │
│  (move/attack/   │
│   wait/special)  │
└──────────────────┘
```

---

## Class Diagrams

### Bot Hierarchy

```
                    ┌──────────────┐
                    │  AIStrategy  │ <<abstract>>
                    │──────────────│
                    │+ decide()    │
                    └──────┬───────┘
                           │
         ┌─────────────────┼─────────────────┐
         │                 │                 │
         ▼                 ▼                 ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   RandomAI   │  │   GreedyAI   │  │ DefensiveAI  │
└──────────────┘  └──────────────┘  └──────────────┘
                                            │
                                    ┌───────┴───────┐
                                    │   HunterAI    │
                                    └───────────────┘

┌──────────────────────────────────────────────────────┐
│                        Bot                            │
│──────────────────────────────────────────────────────│
│- name: str                                           │
│- health: int                                         │
│- position: Tuple[int, int]                           │
│- facing: Direction                                   │
│- attack_range: int                                   │
│- attack_damage: int                                  │
│- ai_strategy: AIStrategy                             │
│──────────────────────────────────────────────────────│
│+ is_alive: bool                                      │
│+ symbol: str                                         │
│+ get_state(): BotState                               │
│+ decide_action(GameState): Action                    │
│+ take_damage(int): int                               │
│+ move(Direction, width, height): bool                │
│+ can_attack(Tuple[int, int]): bool                   │
└──────────────────────────────────────────────────────┘
```

### Game Component Relationships

```
┌─────────────────┐       ┌─────────────────┐
│      Game       │◄──────│    Reporter     │
│─────────────────│       │─────────────────│
│- arena: Arena   │       │- events: List   │
│- reporter       │       │- start_time     │
│- turn_number    │       │─────────────────│
│─────────────────│       │+ log_action()   │
│+ add_bot()      │       │+ end_game()     │
│+ run()          │       │+ to_json()      │
└────────┬────────┘       └─────────────────┘
         │
         │ contains
         ▼
┌─────────────────┐       ┌─────────────────┐
│      Arena      │◄──────│       Bot       │
│─────────────────│       │─────────────────│
│- bots: List     │       │- ai_strategy    │
│- obstacles      │       │- stats          │
│- powerups       │       └─────────────────┘
│─────────────────│
│+ move_bot()     │
│+ process_attack()│
│+ render()       │
└─────────────────┘
```

---

## Design Patterns

### 1. Strategy Pattern (AI)

AI strategies are interchangeable algorithms implementing a common interface.

```python
class AIStrategy(ABC):
    @abstractmethod
    def decide(self, game_state: GameState) -> Action:
        pass

# Usage
bot = Bot(name="Test", ai_strategy=GreedyAI())
bot.ai_strategy = HunterAI()  # Can swap at runtime
```

### 2. Factory Pattern (AI Creation)

```python
AI_STRATEGIES = {
    "random": RandomAI,
    "greedy": GreedyAI,
    "defensive": DefensiveAI,
    "hunter": HunterAI,
}

def create_ai(name: str, **kwargs) -> AIStrategy:
    return AI_STRATEGIES[name](**kwargs)
```

### 3. Observer Pattern (Reporter)

The Reporter observes game events and maintains logs.

```python
reporter.log_action(turn, bot, "attack", details)
reporter.log_death(turn, bot, killer)
```

### 4. Facade Pattern (Game)

The Game class provides a simple interface to complex subsystems.

```python
game = create_game(bot_count=4, arena_size=10)
summary = game.run()  # Hides complexity
```

### 5. Immutable Data Transfer Objects

GameState and BotState are immutable snapshots for safe AI decision-making.

```python
@dataclass(frozen=True)  # Conceptually immutable
class BotState:
    name: str
    health: int
    position: Tuple[int, int]
    ...
```

---

## Extensibility

### Adding a New AI Strategy

1. Create a new class extending `AIStrategy`:

```python
class AggressiveAI(AIStrategy):
    """AI that always attacks, never retreats."""
    
    def decide(self, game_state: GameState) -> Action:
        # Implementation
        pass
```

2. Register in the factory:

```python
AI_STRATEGIES["aggressive"] = AggressiveAI
```

3. Use via CLI:

```bash
python run.py --ai aggressive
```

### Adding New Power-up Types

1. Add symbol mapping in Arena:

```python
symbols = {"health": "+", "damage": "!", "range": "*", "shield": "@"}
```

2. Add handling in `check_powerups()`:

```python
elif powerup.powerup_type == "shield":
    bot.shield = powerup.value
```

### Adding New Bot Types

Create specialized bot subclasses:

```python
class HeavyBot(Bot):
    """Slow but powerful bot."""
    
    def __init__(self, name: str):
        super().__init__(
            name=name,
            health=200,
            attack_damage=40,
            attack_range=1,
        )
```

---

## Testing Strategy

### Unit Tests

Each module has corresponding unit tests:

| Module | Test File | Focus |
|--------|-----------|-------|
| `utils.py` | `test_utils.py` | Pure functions |
| `bot.py` | `test_bot.py` | Bot behavior, AI logic |
| `arena.py` | `test_arena.py` | Spatial mechanics |
| `game.py` | `test_game.py` | Game flow |
| `reporter.py` | `test_reporter.py` | Logging, output |

### Test Categories

1. **Unit Tests**: Individual function/method behavior
2. **Integration Tests**: Component interaction
3. **Property Tests**: Invariants (e.g., health never negative)

### Running Tests

```bash
# All tests
pytest tests/ -v

# With coverage
pytest tests/ -v --cov=src --cov-report=term-missing

# Specific module
pytest tests/test_bot.py -v
```

### Coverage Goals

Target: **75%+ code coverage**

Current coverage areas:
- Bot creation and state management
- AI decision making
- Arena mechanics (movement, attacks, power-ups)
- Game flow and win conditions
- Reporter output formats

---

## Performance Considerations

### Time Complexity

| Operation | Complexity | Notes |
|-----------|------------|-------|
| Bot decision | O(n) | n = number of bots |
| Move resolution | O(n) | Single pass |
| Attack resolution | O(n²) | Each bot checks each target |
| Rendering | O(w×h + n) | Grid traversal |

### Space Complexity

- Arena grid: O(w×h) conceptual, but sparse storage
- Bot list: O(n)
- Event log: O(turns × actions)

### Optimization Opportunities

1. Spatial indexing for large arenas
2. Action batching for parallel resolution
3. Lazy rendering for non-visual mode

---

## Future Architecture Considerations

See [SUGGESTIONS.md](SUGGESTIONS.md) for detailed enhancement proposals including:

- Network multiplayer support
- Plugin system for custom content
- Replay system
- Tournament mode
- Spectator mode with web interface
