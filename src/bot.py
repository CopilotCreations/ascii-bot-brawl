"""Bot class and AI logic for Battle Bots Simulator."""

from typing import Dict, Any, Optional, Tuple, List, Callable
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
import random

from .utils import Direction, DIRECTION_VECTORS, manhattan_distance, direction_to_target


@dataclass
class Action:
    """Represents an action a bot can take."""
    action_type: str  # "move", "attack", "special", "wait"
    direction: Optional[Direction] = None
    target: Optional[Tuple[int, int]] = None
    special_type: Optional[str] = None


@dataclass
class BotState:
    """Immutable snapshot of a bot's state for AI decision making."""
    name: str
    health: int
    max_health: int
    position: Tuple[int, int]
    facing: Direction
    attack_range: int
    attack_damage: int
    is_alive: bool


@dataclass
class GameState:
    """Game state passed to bot AI for decision making."""
    arena_width: int
    arena_height: int
    current_bot: BotState
    other_bots: List[BotState]
    obstacles: List[Tuple[int, int]] = field(default_factory=list)
    powerups: List[Tuple[int, int, str]] = field(default_factory=list)
    turn_number: int = 0


class Bot:
    """
    Represents a battle bot in the arena.
    
    Attributes:
        name: Bot's display name
        health: Current health points
        max_health: Maximum health points
        position: Current (x, y) position in arena
        facing: Current facing direction
        attack_range: Range of attacks in grid units
        attack_damage: Damage dealt per attack
        ai_strategy: AI strategy for decision making
    """
    
    def __init__(
        self,
        name: str,
        health: int = 100,
        position: Tuple[int, int] = (0, 0),
        facing: Direction = Direction.UP,
        attack_range: int = 1,
        attack_damage: int = 20,
        ai_strategy: Optional["AIStrategy"] = None,
    ):
        """
        Initialize a new bot.
        
        Args:
            name: Bot's display name
            health: Initial health points (default 100)
            position: Initial position (default (0, 0))
            facing: Initial facing direction (default UP)
            attack_range: Attack range in grid units (default 1)
            attack_damage: Damage per attack (default 20)
            ai_strategy: AI strategy for decision making
        """
        self.name = name
        self.health = health
        self.max_health = health
        self.position = position
        self.facing = facing
        self.attack_range = attack_range
        self.attack_damage = attack_damage
        self.ai_strategy = ai_strategy or RandomAI()
        
        # Statistics
        self.damage_dealt: int = 0
        self.damage_taken: int = 0
        self.kills: int = 0
        self.moves_made: int = 0
        self.attacks_made: int = 0
    
    @property
    def is_alive(self) -> bool:
        """Check if bot is still alive.

        Returns:
            True if the bot has health greater than zero.
        """
        return self.health > 0
    
    @property
    def symbol(self) -> str:
        """Get the ASCII symbol for this bot.

        Returns:
            The first character of the bot's name in uppercase,
            or '?' if the name is empty.
        """
        return self.name[0].upper() if self.name else "?"
    
    def get_state(self) -> BotState:
        """Get immutable state snapshot of this bot.

        Returns:
            A BotState dataclass containing a copy of all relevant bot attributes.
        """
        return BotState(
            name=self.name,
            health=self.health,
            max_health=self.max_health,
            position=self.position,
            facing=self.facing,
            attack_range=self.attack_range,
            attack_damage=self.attack_damage,
            is_alive=self.is_alive,
        )
    
    def decide_action(self, game_state: GameState) -> Action:
        """
        Decide on an action based on current game state.
        
        Args:
            game_state: Current state of the game
        
        Returns:
            Action to take this turn
        """
        return self.ai_strategy.decide(game_state)
    
    def take_damage(self, damage: int) -> int:
        """
        Apply damage to this bot.
        
        Args:
            damage: Amount of damage to apply
        
        Returns:
            Actual damage taken
        """
        actual_damage = min(damage, self.health)
        self.health -= actual_damage
        self.damage_taken += actual_damage
        return actual_damage
    
    def move(self, direction: Direction, width: int, height: int) -> bool:
        """
        Move the bot in a direction if valid.
        
        Args:
            direction: Direction to move
            width: Arena width
            height: Arena height
        
        Returns:
            True if move was successful
        """
        dx, dy = DIRECTION_VECTORS[direction]
        new_x = self.position[0] + dx
        new_y = self.position[1] + dy
        
        if 0 <= new_x < width and 0 <= new_y < height:
            self.position = (new_x, new_y)
            self.facing = direction
            self.moves_made += 1
            return True
        return False
    
    def can_attack(self, target_pos: Tuple[int, int]) -> bool:
        """
        Check if this bot can attack a target position.
        
        Args:
            target_pos: Position to attack
        
        Returns:
            True if target is in range
        """
        return manhattan_distance(self.position, target_pos) <= self.attack_range
    
    def __repr__(self) -> str:
        """Return a string representation of the bot.

        Returns:
            A string showing the bot's name, health, and position.
        """
        return f"Bot({self.name}, hp={self.health}, pos={self.position})"


class AIStrategy(ABC):
    """Abstract base class for bot AI strategies."""
    
    @abstractmethod
    def decide(self, game_state: GameState) -> Action:
        """
        Decide on an action based on game state.
        
        Args:
            game_state: Current state of the game
        
        Returns:
            Action to take
        """
        pass


class RandomAI(AIStrategy):
    """AI that makes random decisions."""
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialize random AI.
        
        Args:
            seed: Optional random seed for reproducibility
        """
        self.rng = random.Random(seed)
    
    def decide(self, game_state: GameState) -> Action:
        """Make a random decision.

        Randomly chooses between moving, attacking, or waiting. If attacking,
        selects a random enemy within range.

        Args:
            game_state: Current state of the game.

        Returns:
            A randomly chosen Action.
        """
        action_type = self.rng.choice(["move", "attack", "wait"])
        
        if action_type == "move":
            direction = self.rng.choice(list(Direction))
            return Action(action_type="move", direction=direction)
        
        elif action_type == "attack" and game_state.other_bots:
            # Attack a random enemy if any in range
            current_pos = game_state.current_bot.position
            attack_range = game_state.current_bot.attack_range
            
            in_range = [
                bot for bot in game_state.other_bots
                if bot.is_alive and manhattan_distance(current_pos, bot.position) <= attack_range
            ]
            
            if in_range:
                target = self.rng.choice(in_range)
                return Action(action_type="attack", target=target.position)
        
        return Action(action_type="wait")


class GreedyAI(AIStrategy):
    """AI that always attacks the nearest enemy or moves towards them."""
    
    def decide(self, game_state: GameState) -> Action:
        """Find nearest enemy and attack or move towards them.

        Args:
            game_state: Current state of the game.

        Returns:
            An Action to attack the nearest enemy if in range,
            otherwise move towards them.
        """
        current_pos = game_state.current_bot.position
        attack_range = game_state.current_bot.attack_range
        
        # Filter alive enemies
        alive_enemies = [bot for bot in game_state.other_bots if bot.is_alive]
        
        if not alive_enemies:
            return Action(action_type="wait")
        
        # Find nearest enemy
        nearest = min(
            alive_enemies,
            key=lambda bot: manhattan_distance(current_pos, bot.position)
        )
        
        distance = manhattan_distance(current_pos, nearest.position)
        
        # Attack if in range
        if distance <= attack_range:
            return Action(action_type="attack", target=nearest.position)
        
        # Otherwise move towards nearest enemy
        direction = direction_to_target(current_pos, nearest.position)
        return Action(action_type="move", direction=direction)


class DefensiveAI(AIStrategy):
    """AI that attacks when possible but tries to maintain distance."""
    
    def __init__(self, preferred_distance: int = 2):
        """
        Initialize defensive AI.
        
        Args:
            preferred_distance: Preferred distance from enemies
        """
        self.preferred_distance = preferred_distance
    
    def decide(self, game_state: GameState) -> Action:
        """Attack if possible, otherwise maintain distance.

        Attacks the lowest health enemy in range. If no enemies are in range,
        moves to maintain the preferred distance from the nearest enemy.

        Args:
            game_state: Current state of the game.

        Returns:
            An Action to attack, move, or wait based on enemy positions.
        """
        current_pos = game_state.current_bot.position
        attack_range = game_state.current_bot.attack_range
        
        alive_enemies = [bot for bot in game_state.other_bots if bot.is_alive]
        
        if not alive_enemies:
            return Action(action_type="wait")
        
        # Find enemies in range
        in_range = [
            bot for bot in alive_enemies
            if manhattan_distance(current_pos, bot.position) <= attack_range
        ]
        
        # Attack lowest health enemy in range
        if in_range:
            target = min(in_range, key=lambda bot: bot.health)
            return Action(action_type="attack", target=target.position)
        
        # Find nearest enemy
        nearest = min(
            alive_enemies,
            key=lambda bot: manhattan_distance(current_pos, bot.position)
        )
        
        distance = manhattan_distance(current_pos, nearest.position)
        
        # Move away if too close
        if distance < self.preferred_distance:
            # Move opposite direction
            direction = direction_to_target(current_pos, nearest.position)
            opposite = {
                Direction.UP: Direction.DOWN,
                Direction.DOWN: Direction.UP,
                Direction.LEFT: Direction.RIGHT,
                Direction.RIGHT: Direction.LEFT,
            }
            return Action(action_type="move", direction=opposite[direction])
        
        # Move towards if too far
        if distance > self.preferred_distance + attack_range:
            direction = direction_to_target(current_pos, nearest.position)
            return Action(action_type="move", direction=direction)
        
        return Action(action_type="wait")


class HunterAI(AIStrategy):
    """AI that focuses on weakest enemies."""
    
    def decide(self, game_state: GameState) -> Action:
        """Hunt the weakest enemy.

        Targets the enemy with the lowest health. Attacks if in range,
        otherwise moves towards them.

        Args:
            game_state: Current state of the game.

        Returns:
            An Action to attack or move towards the weakest enemy.
        """
        current_pos = game_state.current_bot.position
        attack_range = game_state.current_bot.attack_range
        
        alive_enemies = [bot for bot in game_state.other_bots if bot.is_alive]
        
        if not alive_enemies:
            return Action(action_type="wait")
        
        # Find weakest enemy
        weakest = min(alive_enemies, key=lambda bot: bot.health)
        distance = manhattan_distance(current_pos, weakest.position)
        
        # Attack if in range
        if distance <= attack_range:
            return Action(action_type="attack", target=weakest.position)
        
        # Move towards weakest
        direction = direction_to_target(current_pos, weakest.position)
        return Action(action_type="move", direction=direction)


# Factory for creating AI strategies by name
AI_STRATEGIES: Dict[str, Callable[[], AIStrategy]] = {
    "random": RandomAI,
    "greedy": GreedyAI,
    "defensive": DefensiveAI,
    "hunter": HunterAI,
}


def create_ai(name: str, **kwargs) -> AIStrategy:
    """
    Create an AI strategy by name.
    
    Args:
        name: Name of the AI strategy
        **kwargs: Additional arguments for the AI constructor
    
    Returns:
        AIStrategy instance
    
    Raises:
        ValueError: If AI strategy name is not recognized
    """
    if name not in AI_STRATEGIES:
        raise ValueError(f"Unknown AI strategy: {name}. Available: {list(AI_STRATEGIES.keys())}")
    return AI_STRATEGIES[name](**kwargs)
