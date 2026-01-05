"""Unit tests for reporter module."""

import pytest
import json
from src.reporter import Reporter, TurnEvent, BotStats, GameSummary
from src.bot import Bot


class TestTurnEvent:
    """Tests for TurnEvent dataclass."""
    
    def test_turn_event_creation(self):
        """Test creating a turn event.

        Verifies that a TurnEvent can be created with turn number, bot name,
        action type, and details dictionary, and that all attributes are
        correctly stored.
        """
        event = TurnEvent(
            turn_number=1,
            bot_name="Test",
            action_type="move",
            details={"direction": "up"},
        )
        assert event.turn_number == 1
        assert event.bot_name == "Test"
        assert event.action_type == "move"
        assert event.details["direction"] == "up"


class TestBotStats:
    """Tests for BotStats dataclass."""
    
    def test_bot_stats_creation(self):
        """Test creating bot stats.

        Verifies that a BotStats object can be created with all required
        statistics fields and that values are correctly stored.
        """
        stats = BotStats(
            name="TestBot",
            final_health=50,
            max_health=100,
            damage_dealt=150,
            damage_taken=50,
            kills=2,
            moves_made=10,
            attacks_made=5,
            survived=True,
            placement=1,
        )
        assert stats.name == "TestBot"
        assert stats.final_health == 50
        assert stats.kills == 2
        assert stats.survived is True


class TestGameSummary:
    """Tests for GameSummary dataclass."""
    
    def test_game_summary_creation(self):
        """Test creating game summary.

        Verifies that a GameSummary can be created with winner, turns,
        duration, arena size, bot count, and stats list.
        """
        summary = GameSummary(
            winner="TestBot",
            total_turns=25,
            game_duration_seconds=1.5,
            arena_size=(10, 10),
            bot_count=4,
            bot_stats=[],
            is_tie=False,
        )
        assert summary.winner == "TestBot"
        assert summary.total_turns == 25
        assert summary.is_tie is False
    
    def test_game_summary_tie(self):
        """Test game summary for tie.

        Verifies that a GameSummary correctly handles tie games with
        no winner and a list of tie participants.
        """
        summary = GameSummary(
            winner=None,
            total_turns=100,
            game_duration_seconds=5.0,
            arena_size=(10, 10),
            bot_count=2,
            bot_stats=[],
            is_tie=True,
            tie_participants=["Bot1", "Bot2"],
        )
        assert summary.winner is None
        assert summary.is_tie is True
        assert len(summary.tie_participants) == 2


class TestReporter:
    """Tests for Reporter class."""
    
    def test_reporter_creation(self):
        """Test creating a reporter.

        Verifies that a Reporter is created with verbose=False by default
        and an empty events list.
        """
        reporter = Reporter()
        assert reporter.verbose is False
        assert len(reporter.events) == 0
    
    def test_reporter_creation_verbose(self):
        """Test creating verbose reporter.

        Verifies that a Reporter can be created with verbose=True.
        """
        reporter = Reporter(verbose=True)
        assert reporter.verbose is True
    
    def test_reporter_start_game(self):
        """Test starting game logging.

        Verifies that start_game initializes the start time and adds
        appropriate log entries for the game start and participating bots.
        """
        reporter = Reporter()
        bots = [
            Bot(name="Alpha"),
            Bot(name="Bravo"),
        ]
        
        reporter.start_game(bots, (10, 10))
        
        assert reporter.start_time is not None
        log = reporter.get_log()
        assert "Battle Bots" in log
        assert "Alpha" in log
        assert "Bravo" in log
    
    def test_reporter_log_turn_start(self):
        """Test logging turn start.

        Verifies that log_turn_start adds a turn header to the log.
        """
        reporter = Reporter()
        bots = [Bot(name="Test")]
        reporter.start_game(bots, (10, 10))
        
        reporter.log_turn_start(1, 2)
        
        log = reporter.get_log()
        assert "Turn 1" in log
    
    def test_reporter_log_action_move(self):
        """Test logging move action.

        Verifies that log_action correctly records a move action event
        and adds it to the events list.
        """
        reporter = Reporter()
        bots = [Bot(name="Test")]
        reporter.start_game(bots, (10, 10))
        
        reporter.log_action(1, bots[0], "move", {"direction": "up"})
        
        assert len(reporter.events) == 1
        assert reporter.events[0].action_type == "move"
        log = reporter.get_log()
        assert "move" in log
    
    def test_reporter_log_action_attack(self):
        """Test logging attack action.

        Verifies that log_action correctly records an attack action
        with target and damage information.
        """
        reporter = Reporter()
        bots = [Bot(name="Attacker"), Bot(name="Target")]
        reporter.start_game(bots, (10, 10))
        
        reporter.log_action(
            1,
            bots[0],
            "attack",
            {"target": "Target", "damage": 20},
        )
        
        assert len(reporter.events) == 1
        log = reporter.get_log()
        assert "attack" in log
        assert "Target" in log
    
    def test_reporter_log_death(self):
        """Test logging bot death.

        Verifies that log_death records a bot elimination with the
        victim and killer information in the log.
        """
        reporter = Reporter()
        bots = [Bot(name="Victim"), Bot(name="Killer")]
        reporter.start_game(bots, (10, 10))
        
        reporter.log_death(1, bots[0], bots[1])
        
        log = reporter.get_log()
        assert "eliminated" in log
        assert "Victim" in log
        assert "Killer" in log
    
    def test_reporter_log_powerup(self):
        """Test logging power-up collection.

        Verifies that log_powerup records when a bot collects a power-up
        with the type and value information.
        """
        reporter = Reporter()
        bots = [Bot(name="Test")]
        reporter.start_game(bots, (10, 10))
        
        reporter.log_powerup(1, bots[0], "health", 25)
        
        log = reporter.get_log()
        assert "health" in log
        assert "power-up" in log
    
    def test_reporter_end_game(self):
        """Test ending game and getting summary.

        Verifies that end_game sets the end time and returns a valid
        GameSummary with the correct winner and turn count.
        """
        reporter = Reporter()
        bots = [
            Bot(name="Winner"),
            Bot(name="Loser", health=0),
        ]
        bots[0].damage_dealt = 100
        bots[0].kills = 1
        
        reporter.start_game(bots, (10, 10))
        summary = reporter.end_game(bots, (10, 10), 15)
        
        assert reporter.end_time is not None
        assert isinstance(summary, GameSummary)
        assert summary.winner == "Winner"
        assert summary.total_turns == 15
    
    def test_reporter_end_game_tie(self):
        """Test ending game with tie.

        Verifies that end_game correctly identifies a tie when multiple
        bots survive and sets tie_participants accordingly.
        """
        reporter = Reporter()
        bots = [
            Bot(name="Bot1"),
            Bot(name="Bot2"),
        ]
        
        reporter.start_game(bots, (10, 10))
        summary = reporter.end_game(bots, (10, 10), 100)
        
        assert summary.is_tie is True
        assert len(summary.tie_participants) == 2
    
    def test_reporter_format_summary(self):
        """Test formatting game summary.

        Verifies that format_summary produces a human-readable string
        containing the winner and game statistics.
        """
        reporter = Reporter()
        
        stats = [
            BotStats(
                name="Winner",
                final_health=50,
                max_health=100,
                damage_dealt=100,
                damage_taken=50,
                kills=1,
                moves_made=10,
                attacks_made=5,
                survived=True,
                placement=1,
            ),
        ]
        
        summary = GameSummary(
            winner="Winner",
            total_turns=20,
            game_duration_seconds=1.0,
            arena_size=(10, 10),
            bot_count=2,
            bot_stats=stats,
        )
        
        formatted = reporter.format_summary(summary)
        assert "GAME OVER" in formatted
        assert "Winner" in formatted
        assert "20" in formatted  # total turns
    
    def test_reporter_format_summary_tie(self):
        """Test formatting tie game summary.

        Verifies that format_summary correctly formats a tie game
        with all tie participants listed.
        """
        reporter = Reporter()
        
        summary = GameSummary(
            winner=None,
            total_turns=100,
            game_duration_seconds=5.0,
            arena_size=(10, 10),
            bot_count=2,
            bot_stats=[],
            is_tie=True,
            tie_participants=["Bot1", "Bot2"],
        )
        
        formatted = reporter.format_summary(summary)
        assert "TIE" in formatted
        assert "Bot1" in formatted
        assert "Bot2" in formatted
    
    def test_reporter_to_json(self):
        """Test converting summary to JSON.

        Verifies that to_json produces valid JSON containing winner,
        total_turns, bot_stats, and events.
        """
        reporter = Reporter()
        bots = [Bot(name="Test")]
        reporter.start_game(bots, (10, 10))
        reporter.log_action(1, bots[0], "move", {"direction": "up"})
        
        summary = reporter.end_game(bots, (10, 10), 10)
        json_str = reporter.to_json(summary)
        
        data = json.loads(json_str)
        assert "winner" in data
        assert "total_turns" in data
        assert "bot_stats" in data
        assert "events" in data
    
    def test_reporter_get_log(self):
        """Test getting full log.

        Verifies that get_log returns a non-empty string containing
        all logged game events.
        """
        reporter = Reporter()
        bots = [Bot(name="Test")]
        reporter.start_game(bots, (10, 10))
        reporter.log_turn_start(1, 1)
        
        log = reporter.get_log()
        assert isinstance(log, str)
        assert len(log) > 0
