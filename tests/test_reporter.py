"""Unit tests for reporter module."""

import pytest
import json
from src.reporter import Reporter, TurnEvent, BotStats, GameSummary
from src.bot import Bot


class TestTurnEvent:
    """Tests for TurnEvent dataclass."""
    
    def test_turn_event_creation(self):
        """Test creating a turn event."""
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
        """Test creating bot stats."""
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
        """Test creating game summary."""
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
        """Test game summary for tie."""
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
        """Test creating a reporter."""
        reporter = Reporter()
        assert reporter.verbose is False
        assert len(reporter.events) == 0
    
    def test_reporter_creation_verbose(self):
        """Test creating verbose reporter."""
        reporter = Reporter(verbose=True)
        assert reporter.verbose is True
    
    def test_reporter_start_game(self):
        """Test starting game logging."""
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
        """Test logging turn start."""
        reporter = Reporter()
        bots = [Bot(name="Test")]
        reporter.start_game(bots, (10, 10))
        
        reporter.log_turn_start(1, 2)
        
        log = reporter.get_log()
        assert "Turn 1" in log
    
    def test_reporter_log_action_move(self):
        """Test logging move action."""
        reporter = Reporter()
        bots = [Bot(name="Test")]
        reporter.start_game(bots, (10, 10))
        
        reporter.log_action(1, bots[0], "move", {"direction": "up"})
        
        assert len(reporter.events) == 1
        assert reporter.events[0].action_type == "move"
        log = reporter.get_log()
        assert "move" in log
    
    def test_reporter_log_action_attack(self):
        """Test logging attack action."""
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
        """Test logging bot death."""
        reporter = Reporter()
        bots = [Bot(name="Victim"), Bot(name="Killer")]
        reporter.start_game(bots, (10, 10))
        
        reporter.log_death(1, bots[0], bots[1])
        
        log = reporter.get_log()
        assert "eliminated" in log
        assert "Victim" in log
        assert "Killer" in log
    
    def test_reporter_log_powerup(self):
        """Test logging power-up collection."""
        reporter = Reporter()
        bots = [Bot(name="Test")]
        reporter.start_game(bots, (10, 10))
        
        reporter.log_powerup(1, bots[0], "health", 25)
        
        log = reporter.get_log()
        assert "health" in log
        assert "power-up" in log
    
    def test_reporter_end_game(self):
        """Test ending game and getting summary."""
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
        """Test ending game with tie."""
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
        """Test formatting game summary."""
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
        """Test formatting tie game summary."""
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
        """Test converting summary to JSON."""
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
        """Test getting full log."""
        reporter = Reporter()
        bots = [Bot(name="Test")]
        reporter.start_game(bots, (10, 10))
        reporter.log_turn_start(1, 1)
        
        log = reporter.get_log()
        assert isinstance(log, str)
        assert len(log) > 0
