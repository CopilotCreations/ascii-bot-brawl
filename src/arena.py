"""Arena class and game mechanics for Battle Bots Simulator."""

from typing import List, Optional, Tuple, Dict, Set
from dataclasses import dataclass, field
import random

from .bot import Bot, GameState, Action
from .utils import Direction, DIRECTION_SYMBOLS, is_valid_position, manhattan_distance


@dataclass
class Obstacle:
    """Represents an obstacle in the arena."""
    position: Tuple[int, int]
    symbol: str = "#"
    destructible: bool = False
    health: int = 50


@dataclass
class PowerUp:
    """Represents a power-up in the arena."""
    position: Tuple[int, int]
    powerup_type: str  # "health", "damage", "range"
    value: int = 25
    symbol: str = "+"


class Arena:
    """
    The battle arena where bots fight.
    
    Attributes:
        width: Arena width in grid units
        height: Arena height in grid units
        bots: List of bots in the arena
        obstacles: List of obstacles
        powerups: List of active power-ups
    """
    
    EMPTY_CELL = "."
    OBSTACLE_SYMBOL = "#"
    
    def __init__(
        self,
        width: int = 10,
        height: int = 10,
        obstacles: Optional[List[Obstacle]] = None,
        powerups: Optional[List[PowerUp]] = None,
    ):
        """
        Initialize the arena.
        
        Args:
            width: Arena width (default 10)
            height: Arena height (default 10)
            obstacles: Initial obstacles (default empty)
            powerups: Initial power-ups (default empty)
        """
        self.width = width
        self.height = height
        self.bots: List[Bot] = []
        self.obstacles = obstacles or []
        self.powerups = powerups or []
        self._occupied_positions: Set[Tuple[int, int]] = set()
    
    def add_bot(self, bot: Bot) -> bool:
        """
        Add a bot to the arena.
        
        Args:
            bot: Bot to add
        
        Returns:
            True if bot was added successfully
        """
        if not self.is_position_valid(bot.position):
            return False
        
        if self.is_position_occupied(bot.position):
            return False
        
        self.bots.append(bot)
        self._occupied_positions.add(bot.position)
        return True
    
    def add_bot_at_random_position(self, bot: Bot) -> bool:
        """
        Add a bot at a random valid position.
        
        Args:
            bot: Bot to add
        
        Returns:
            True if bot was placed successfully
        """
        available = self.get_available_positions()
        if not available:
            return False
        
        bot.position = random.choice(available)
        return self.add_bot(bot)
    
    def remove_bot(self, bot: Bot) -> bool:
        """
        Remove a bot from the arena.
        
        Args:
            bot: Bot to remove
        
        Returns:
            True if bot was removed
        """
        if bot in self.bots:
            self.bots.remove(bot)
            self._occupied_positions.discard(bot.position)
            return True
        return False
    
    def get_bot_at(self, position: Tuple[int, int]) -> Optional[Bot]:
        """
        Get the bot at a specific position.
        
        Args:
            position: Position to check
        
        Returns:
            Bot at position or None
        """
        for bot in self.bots:
            if bot.position == position and bot.is_alive:
                return bot
        return None
    
    def get_alive_bots(self) -> List[Bot]:
        """Get all alive bots in the arena.

        Returns:
            List[Bot]: A list of all bots that are currently alive.
        """
        return [bot for bot in self.bots if bot.is_alive]
    
    def is_position_valid(self, position: Tuple[int, int]) -> bool:
        """
        Check if a position is within arena bounds.
        
        Args:
            position: Position to check
        
        Returns:
            True if position is valid
        """
        return is_valid_position(position[0], position[1], self.width, self.height)
    
    def is_position_occupied(self, position: Tuple[int, int]) -> bool:
        """
        Check if a position is occupied by a bot or obstacle.
        
        Args:
            position: Position to check
        
        Returns:
            True if position is occupied
        """
        # Check bots
        for bot in self.bots:
            if bot.position == position and bot.is_alive:
                return True
        
        # Check obstacles
        for obstacle in self.obstacles:
            if obstacle.position == position:
                return True
        
        return False
    
    def get_available_positions(self) -> List[Tuple[int, int]]:
        """Get all unoccupied positions in the arena.

        Returns:
            List[Tuple[int, int]]: A list of (x, y) positions that are not
                occupied by bots or obstacles.
        """
        available = []
        for x in range(self.width):
            for y in range(self.height):
                pos = (x, y)
                if not self.is_position_occupied(pos):
                    available.append(pos)
        return available
    
    def get_powerup_at(self, position: Tuple[int, int]) -> Optional[PowerUp]:
        """
        Get power-up at a position.
        
        Args:
            position: Position to check
        
        Returns:
            PowerUp at position or None
        """
        for powerup in self.powerups:
            if powerup.position == position:
                return powerup
        return None
    
    def remove_powerup(self, powerup: PowerUp) -> None:
        """Remove a power-up from the arena.

        Args:
            powerup: The PowerUp instance to remove from the arena.
        """
        if powerup in self.powerups:
            self.powerups.remove(powerup)
    
    def spawn_random_powerup(self, powerup_type: str = "health") -> Optional[PowerUp]:
        """
        Spawn a random power-up in the arena.
        
        Args:
            powerup_type: Type of power-up to spawn
        
        Returns:
            Created PowerUp or None if no space available
        """
        available = self.get_available_positions()
        # Don't spawn on power-up positions
        available = [p for p in available if self.get_powerup_at(p) is None]
        
        if not available:
            return None
        
        symbols = {"health": "+", "damage": "!", "range": "*"}
        values = {"health": 25, "damage": 10, "range": 1}
        
        powerup = PowerUp(
            position=random.choice(available),
            powerup_type=powerup_type,
            value=values.get(powerup_type, 25),
            symbol=symbols.get(powerup_type, "+"),
        )
        self.powerups.append(powerup)
        return powerup
    
    def add_random_obstacles(self, count: int) -> int:
        """
        Add random obstacles to the arena.
        
        Args:
            count: Number of obstacles to add
        
        Returns:
            Number of obstacles actually added
        """
        added = 0
        for _ in range(count):
            available = self.get_available_positions()
            if not available:
                break
            
            pos = random.choice(available)
            self.obstacles.append(Obstacle(position=pos))
            added += 1
        
        return added
    
    def get_game_state(self, current_bot: Bot) -> GameState:
        """
        Create a game state snapshot for a bot's decision making.
        
        Args:
            current_bot: The bot requesting the state
        
        Returns:
            GameState with current arena information
        """
        other_bots = [
            bot.get_state() for bot in self.bots
            if bot != current_bot
        ]
        
        obstacle_positions = [obs.position for obs in self.obstacles]
        powerup_info = [
            (p.position[0], p.position[1], p.powerup_type) for p in self.powerups
        ]
        
        return GameState(
            arena_width=self.width,
            arena_height=self.height,
            current_bot=current_bot.get_state(),
            other_bots=other_bots,
            obstacles=obstacle_positions,
            powerups=powerup_info,
        )
    
    def move_bot(self, bot: Bot, direction: Direction) -> bool:
        """
        Move a bot in a direction.
        
        Args:
            bot: Bot to move
            direction: Direction to move
        
        Returns:
            True if move was successful
        """
        from .utils import DIRECTION_VECTORS
        
        dx, dy = DIRECTION_VECTORS[direction]
        new_pos = (bot.position[0] + dx, bot.position[1] + dy)
        
        if not self.is_position_valid(new_pos):
            return False
        
        if self.is_position_occupied(new_pos):
            return False
        
        # Update occupied positions
        self._occupied_positions.discard(bot.position)
        bot.position = new_pos
        bot.facing = direction
        bot.moves_made += 1
        self._occupied_positions.add(new_pos)
        
        return True
    
    def process_attack(
        self, attacker: Bot, target_pos: Tuple[int, int]
    ) -> Optional[Bot]:
        """
        Process an attack from one bot to a position.
        
        Args:
            attacker: Attacking bot
            target_pos: Target position
        
        Returns:
            Target bot if hit, None otherwise
        """
        if not attacker.can_attack(target_pos):
            return None
        
        target = self.get_bot_at(target_pos)
        if target is None:
            return None
        
        damage = attacker.attack_damage
        target.take_damage(damage)
        attacker.damage_dealt += damage
        attacker.attacks_made += 1
        
        if not target.is_alive:
            attacker.kills += 1
            self._occupied_positions.discard(target.position)
        
        return target
    
    def check_powerups(self, bot: Bot) -> Optional[PowerUp]:
        """
        Check if a bot is on a power-up and apply it.
        
        Args:
            bot: Bot to check
        
        Returns:
            PowerUp collected or None
        """
        powerup = self.get_powerup_at(bot.position)
        if powerup is None:
            return None
        
        if powerup.powerup_type == "health":
            bot.health = min(bot.max_health, bot.health + powerup.value)
        elif powerup.powerup_type == "damage":
            bot.attack_damage += powerup.value
        elif powerup.powerup_type == "range":
            bot.attack_range += powerup.value
        
        self.remove_powerup(powerup)
        return powerup
    
    def render(self, show_direction: bool = True) -> str:
        """
        Render the arena as ASCII art.
        
        Args:
            show_direction: Whether to show direction symbols
        
        Returns:
            ASCII representation of the arena
        """
        # Create empty grid
        grid = [[self.EMPTY_CELL for _ in range(self.width)] for _ in range(self.height)]
        
        # Place obstacles
        for obstacle in self.obstacles:
            x, y = obstacle.position
            if 0 <= x < self.width and 0 <= y < self.height:
                grid[y][x] = obstacle.symbol
        
        # Place power-ups
        for powerup in self.powerups:
            x, y = powerup.position
            if 0 <= x < self.width and 0 <= y < self.height:
                grid[y][x] = powerup.symbol
        
        # Place bots
        for bot in self.bots:
            if bot.is_alive:
                x, y = bot.position
                if 0 <= x < self.width and 0 <= y < self.height:
                    if show_direction:
                        grid[y][x] = DIRECTION_SYMBOLS.get(bot.facing, bot.symbol)
                    else:
                        grid[y][x] = bot.symbol
        
        # Build string
        border_h = "+" + "-" * (self.width * 2 + 1) + "+"
        lines = [border_h]
        
        for row in grid:
            line = "| " + " ".join(row) + " |"
            lines.append(line)
        
        lines.append(border_h)
        
        return "\n".join(lines)
    
    def render_with_legend(self) -> str:
        """
        Render the arena with a legend showing bot info.
        
        Returns:
            ASCII representation with legend
        """
        arena_str = self.render()
        
        legend_lines = ["\nLegend:"]
        for bot in self.bots:
            status = "ALIVE" if bot.is_alive else "DEAD"
            symbol = DIRECTION_SYMBOLS.get(bot.facing, bot.symbol)
            legend_lines.append(
                f"  {symbol} = {bot.name} (HP: {bot.health}/{bot.max_health}) [{status}]"
            )
        
        legend_lines.append(f"  {self.EMPTY_CELL} = Empty")
        legend_lines.append(f"  {self.OBSTACLE_SYMBOL} = Obstacle")
        
        if self.powerups:
            legend_lines.append("  + = Health Power-up")
            legend_lines.append("  ! = Damage Power-up")
            legend_lines.append("  * = Range Power-up")
        
        return arena_str + "\n".join(legend_lines)
