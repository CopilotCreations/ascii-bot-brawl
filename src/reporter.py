"""Logging and summary reporting for Battle Bots Simulator."""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field, asdict
import json
from datetime import datetime

from .bot import Bot


@dataclass
class TurnEvent:
    """Represents an event that occurred during a turn."""
    turn_number: int
    bot_name: str
    action_type: str
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class BotStats:
    """Statistics for a single bot."""
    name: str
    final_health: int
    max_health: int
    damage_dealt: int
    damage_taken: int
    kills: int
    moves_made: int
    attacks_made: int
    survived: bool
    placement: int = 0


@dataclass
class GameSummary:
    """Summary of the game."""
    winner: Optional[str]
    total_turns: int
    game_duration_seconds: float
    arena_size: tuple
    bot_count: int
    bot_stats: List[BotStats]
    is_tie: bool = False
    tie_participants: List[str] = field(default_factory=list)


class Reporter:
    """
    Handles logging and reporting for the game.
    
    Tracks events during the game and generates summaries.
    """
    
    def __init__(self, verbose: bool = False):
        """
        Initialize the reporter.
        
        Args:
            verbose: Whether to print events as they occur
        """
        self.verbose = verbose
        self.events: List[TurnEvent] = []
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None
        self._log_lines: List[str] = []
    
    def start_game(self, bots: List[Bot], arena_size: tuple) -> None:
        """
        Record the start of a game.
        
        Args:
            bots: List of participating bots
            arena_size: Tuple of (width, height)
        """
        self.start_time = datetime.now()
        self.events = []
        self._log_lines = []
        
        self._log(f"=== Battle Bots Simulator ===")
        self._log(f"Arena Size: {arena_size[0]}x{arena_size[1]}")
        self._log(f"Participants: {len(bots)}")
        self._log("")
        
        for bot in bots:
            self._log(f"  {bot.name}: HP={bot.health}, ATK={bot.attack_damage}, RNG={bot.attack_range}")
        
        self._log("\n" + "=" * 30 + "\n")
    
    def log_turn_start(self, turn_number: int, alive_count: int) -> None:
        """
        Log the start of a turn.
        
        Args:
            turn_number: Current turn number
            alive_count: Number of bots still alive
        """
        self._log(f"--- Turn {turn_number} ({alive_count} bots remaining) ---")
    
    def log_action(
        self,
        turn_number: int,
        bot: Bot,
        action_type: str,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Log a bot's action.
        
        Args:
            turn_number: Current turn number
            bot: Bot taking action
            action_type: Type of action
            details: Additional action details
        """
        event = TurnEvent(
            turn_number=turn_number,
            bot_name=bot.name,
            action_type=action_type,
            details=details or {},
        )
        self.events.append(event)
        
        detail_str = ""
        if details:
            if action_type == "move":
                detail_str = f" {details.get('direction', '')}"
            elif action_type == "attack":
                target = details.get("target", "")
                damage = details.get("damage", 0)
                detail_str = f" on {target} for {damage} damage"
        
        self._log(f"  {bot.name}: {action_type}{detail_str}")
    
    def log_death(self, turn_number: int, bot: Bot, killer: Optional[Bot] = None) -> None:
        """
        Log a bot's death.
        
        Args:
            turn_number: Current turn number
            bot: Bot that died
            killer: Bot that killed it (if any)
        """
        killer_name = killer.name if killer else "unknown"
        self._log(f"  ** {bot.name} was eliminated by {killer_name}! **")
        
        self.events.append(TurnEvent(
            turn_number=turn_number,
            bot_name=bot.name,
            action_type="death",
            details={"killer": killer_name},
        ))
    
    def log_powerup(self, turn_number: int, bot: Bot, powerup_type: str, value: int) -> None:
        """
        Log a power-up collection.
        
        Args:
            turn_number: Current turn number
            bot: Bot collecting power-up
            powerup_type: Type of power-up
            value: Power-up value
        """
        self._log(f"  {bot.name} collected {powerup_type} power-up (+{value})")
        
        self.events.append(TurnEvent(
            turn_number=turn_number,
            bot_name=bot.name,
            action_type="powerup",
            details={"type": powerup_type, "value": value},
        ))
    
    def end_game(
        self,
        bots: List[Bot],
        arena_size: tuple,
        total_turns: int,
    ) -> GameSummary:
        """
        Generate and return the game summary.
        
        Args:
            bots: All bots that participated
            arena_size: Arena dimensions
            total_turns: Total number of turns played
        
        Returns:
            GameSummary with all game statistics
        """
        self.end_time = datetime.now()
        duration = (self.end_time - self.start_time).total_seconds()
        
        # Determine winner and placements
        alive_bots = [b for b in bots if b.is_alive]
        
        is_tie = len(alive_bots) != 1
        winner = None
        tie_participants = []
        
        if len(alive_bots) == 1:
            winner = alive_bots[0].name
        elif len(alive_bots) > 1:
            tie_participants = [b.name for b in alive_bots]
        
        # Calculate placements based on survival and damage dealt
        sorted_bots = sorted(
            bots,
            key=lambda b: (b.is_alive, b.health, b.damage_dealt),
            reverse=True,
        )
        
        bot_stats = []
        for i, bot in enumerate(sorted_bots):
            stats = BotStats(
                name=bot.name,
                final_health=bot.health,
                max_health=bot.max_health,
                damage_dealt=bot.damage_dealt,
                damage_taken=bot.damage_taken,
                kills=bot.kills,
                moves_made=bot.moves_made,
                attacks_made=bot.attacks_made,
                survived=bot.is_alive,
                placement=i + 1,
            )
            bot_stats.append(stats)
        
        summary = GameSummary(
            winner=winner,
            total_turns=total_turns,
            game_duration_seconds=duration,
            arena_size=arena_size,
            bot_count=len(bots),
            bot_stats=bot_stats,
            is_tie=is_tie,
            tie_participants=tie_participants,
        )
        
        return summary
    
    def format_summary(self, summary: GameSummary) -> str:
        """
        Format the game summary as a readable string.
        
        Args:
            summary: GameSummary to format
        
        Returns:
            Formatted summary string
        """
        lines = [
            "",
            "=" * 50,
            "           GAME OVER",
            "=" * 50,
            "",
        ]
        
        if summary.is_tie:
            lines.append(f"Result: TIE between {', '.join(summary.tie_participants)}")
        else:
            lines.append(f"Winner: {summary.winner}")
        
        lines.extend([
            f"Total Turns: {summary.total_turns}",
            f"Duration: {summary.game_duration_seconds:.2f} seconds",
            f"Arena Size: {summary.arena_size[0]}x{summary.arena_size[1]}",
            "",
            "--- Bot Statistics ---",
        ])
        
        for stats in summary.bot_stats:
            status = "WINNER" if stats.placement == 1 and not summary.is_tie else (
                "SURVIVED" if stats.survived else "ELIMINATED"
            )
            lines.extend([
                f"\n{stats.placement}. {stats.name} [{status}]",
                f"   Health: {stats.final_health}/{stats.max_health}",
                f"   Damage Dealt: {stats.damage_dealt}",
                f"   Damage Taken: {stats.damage_taken}",
                f"   Kills: {stats.kills}",
                f"   Moves: {stats.moves_made}, Attacks: {stats.attacks_made}",
            ])
        
        lines.append("\n" + "=" * 50)
        
        return "\n".join(lines)
    
    def to_json(self, summary: GameSummary) -> str:
        """
        Convert game summary to JSON.
        
        Args:
            summary: GameSummary to convert
        
        Returns:
            JSON string representation
        """
        data = {
            "winner": summary.winner,
            "is_tie": summary.is_tie,
            "tie_participants": summary.tie_participants,
            "total_turns": summary.total_turns,
            "game_duration_seconds": summary.game_duration_seconds,
            "arena_size": {"width": summary.arena_size[0], "height": summary.arena_size[1]},
            "bot_count": summary.bot_count,
            "bot_stats": [asdict(s) for s in summary.bot_stats],
            "events": [asdict(e) for e in self.events],
        }
        return json.dumps(data, indent=2)
    
    def get_log(self) -> str:
        """Get the full game log as a string.
        
        Returns:
            The complete game log with all logged messages joined by newlines.
        """
        return "\n".join(self._log_lines)
    
    def _log(self, message: str) -> None:
        """
        Internal logging method.
        
        Args:
            message: Message to log
        """
        self._log_lines.append(message)
        if self.verbose:
            print(message)
