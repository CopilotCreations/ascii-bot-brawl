"""Main game loop for Battle Bots Simulator."""

from typing import List, Optional, Callable
import time
import random

from .arena import Arena
from .bot import Bot, Action, AIStrategy, RandomAI, GreedyAI, DefensiveAI, HunterAI
from .reporter import Reporter, GameSummary


class Game:
    """
    Main game controller for Battle Bots Simulator.
    
    Manages the game loop, turn order, and win conditions.
    """
    
    DEFAULT_BOT_NAMES = [
        "Alpha", "Bravo", "Charlie", "Delta", "Echo",
        "Foxtrot", "Golf", "Hotel", "India", "Juliet",
    ]
    
    def __init__(
        self,
        arena_width: int = 10,
        arena_height: int = 10,
        turn_delay: float = 0.0,
        max_turns: int = 1000,
        visualize: bool = True,
        verbose: bool = False,
        enable_powerups: bool = False,
        powerup_spawn_rate: float = 0.1,
        obstacle_count: int = 0,
        seed: Optional[int] = None,
    ):
        """
        Initialize the game.
        
        Args:
            arena_width: Width of the arena
            arena_height: Height of the arena
            turn_delay: Delay between turns in seconds
            max_turns: Maximum turns before forcing a tie
            visualize: Whether to display the arena each turn
            verbose: Whether to print detailed logs
            enable_powerups: Whether to spawn power-ups
            powerup_spawn_rate: Probability of spawning a power-up each turn
            obstacle_count: Number of obstacles to place
            seed: Random seed for reproducibility
        """
        self.arena_width = arena_width
        self.arena_height = arena_height
        self.turn_delay = turn_delay
        self.max_turns = max_turns
        self.visualize = visualize
        self.enable_powerups = enable_powerups
        self.powerup_spawn_rate = powerup_spawn_rate
        self.obstacle_count = obstacle_count
        
        if seed is not None:
            random.seed(seed)
        
        self.arena = Arena(width=arena_width, height=arena_height)
        self.reporter = Reporter(verbose=verbose)
        self.turn_number = 0
        self._game_over = False
        self._winner: Optional[Bot] = None
    
    def add_bot(
        self,
        name: Optional[str] = None,
        health: int = 100,
        attack_damage: int = 20,
        attack_range: int = 1,
        ai_strategy: Optional[AIStrategy] = None,
    ) -> Bot:
        """
        Add a bot to the game.
        
        Args:
            name: Bot name (auto-generated if None)
            health: Initial health
            attack_damage: Damage per attack
            attack_range: Attack range
            ai_strategy: AI strategy to use
        
        Returns:
            The created bot
        
        Raises:
            RuntimeError: If no space available in arena
        """
        if name is None:
            used_names = {b.name for b in self.arena.bots}
            for default_name in self.DEFAULT_BOT_NAMES:
                if default_name not in used_names:
                    name = default_name
                    break
            else:
                name = f"Bot{len(self.arena.bots) + 1}"
        
        bot = Bot(
            name=name,
            health=health,
            attack_damage=attack_damage,
            attack_range=attack_range,
            ai_strategy=ai_strategy or RandomAI(),
        )
        
        if not self.arena.add_bot_at_random_position(bot):
            raise RuntimeError(f"No space available to place bot {name}")
        
        return bot
    
    def add_bots(
        self,
        count: int,
        ai_strategies: Optional[List[AIStrategy]] = None,
    ) -> List[Bot]:
        """
        Add multiple bots to the game.
        
        Args:
            count: Number of bots to add
            ai_strategies: List of AI strategies (cycled if shorter than count)
        
        Returns:
            List of created bots
        """
        if ai_strategies is None:
            ai_strategies = [RandomAI(), GreedyAI(), DefensiveAI(), HunterAI()]
        
        bots = []
        for i in range(count):
            ai = ai_strategies[i % len(ai_strategies)]
            bot = self.add_bot(ai_strategy=ai)
            bots.append(bot)
        
        return bots
    
    def setup(self) -> None:
        """Set up the game by placing obstacles and initializing initial state.
        
        Adds random obstacles to the arena based on the configured obstacle count.
        Should be called before running the game loop.
        """
        if self.obstacle_count > 0:
            self.arena.add_random_obstacles(self.obstacle_count)
    
    def run(self) -> GameSummary:
        """
        Run the game until completion.
        
        Returns:
            GameSummary with game results
        """
        self.setup()
        self.reporter.start_game(
            self.arena.bots,
            (self.arena_width, self.arena_height),
        )
        
        if self.visualize:
            print(self.arena.render_with_legend())
            print()
        
        while not self._game_over and self.turn_number < self.max_turns:
            self.turn_number += 1
            self._execute_turn()
            
            if self.turn_delay > 0:
                time.sleep(self.turn_delay)
        
        return self._end_game()
    
    def _execute_turn(self) -> None:
        """Execute a single turn of the game.
        
        Processes all bot actions in order: movement, then attacks.
        Checks for game-ending conditions (one or zero bots remaining).
        Handles power-up spawning and collection, death logging, and
        arena visualization if enabled.
        """
        alive_bots = self.arena.get_alive_bots()
        
        if len(alive_bots) <= 1:
            self._game_over = True
            if alive_bots:
                self._winner = alive_bots[0]
            return
        
        self.reporter.log_turn_start(self.turn_number, len(alive_bots))
        
        # Collect actions from all bots
        actions: List[tuple[Bot, Action]] = []
        for bot in alive_bots:
            game_state = self.arena.get_game_state(bot)
            game_state.turn_number = self.turn_number
            action = bot.decide_action(game_state)
            actions.append((bot, action))
        
        # Resolve moves first
        for bot, action in actions:
            if not bot.is_alive:
                continue
            
            if action.action_type == "move" and action.direction:
                success = self.arena.move_bot(bot, action.direction)
                if success:
                    self.reporter.log_action(
                        self.turn_number,
                        bot,
                        "move",
                        {"direction": action.direction.value},
                    )
                    
                    # Check for power-ups
                    powerup = self.arena.check_powerups(bot)
                    if powerup:
                        self.reporter.log_powerup(
                            self.turn_number,
                            bot,
                            powerup.powerup_type,
                            powerup.value,
                        )
        
        # Resolve attacks
        deaths_this_turn: List[tuple[Bot, Bot]] = []  # (dead_bot, killer)
        
        for bot, action in actions:
            if not bot.is_alive:
                continue
            
            if action.action_type == "attack" and action.target:
                target = self.arena.process_attack(bot, action.target)
                if target:
                    self.reporter.log_action(
                        self.turn_number,
                        bot,
                        "attack",
                        {
                            "target": target.name,
                            "damage": bot.attack_damage,
                            "target_hp_remaining": target.health,
                        },
                    )
                    
                    if not target.is_alive:
                        deaths_this_turn.append((target, bot))
            
            elif action.action_type == "wait":
                self.reporter.log_action(self.turn_number, bot, "wait")
        
        # Log deaths
        for dead_bot, killer in deaths_this_turn:
            self.reporter.log_death(self.turn_number, dead_bot, killer)
        
        # Spawn power-ups
        if self.enable_powerups and random.random() < self.powerup_spawn_rate:
            powerup_type = random.choice(["health", "damage", "range"])
            self.arena.spawn_random_powerup(powerup_type)
        
        # Display arena
        if self.visualize:
            print(self.arena.render_with_legend())
            print()
        
        # Check for game over
        alive_bots = self.arena.get_alive_bots()
        if len(alive_bots) <= 1:
            self._game_over = True
            if alive_bots:
                self._winner = alive_bots[0]
    
    def _end_game(self) -> GameSummary:
        """End the game and generate a summary of the match.
        
        Returns:
            GameSummary: Contains the winner, final bot states, turn count,
                and other statistics about the completed game.
        """
        summary = self.reporter.end_game(
            self.arena.bots,
            (self.arena_width, self.arena_height),
            self.turn_number,
        )
        
        if self.visualize:
            print(self.reporter.format_summary(summary))
        
        return summary


def create_game(
    bot_count: int = 4,
    arena_size: int = 10,
    **kwargs,
) -> Game:
    """
    Factory function to create a game with bots.
    
    Args:
        bot_count: Number of bots to create
        arena_size: Size of the square arena
        **kwargs: Additional arguments passed to Game
    
    Returns:
        Configured Game instance
    """
    game = Game(
        arena_width=arena_size,
        arena_height=arena_size,
        **kwargs,
    )
    game.add_bots(bot_count)
    return game
