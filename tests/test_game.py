"""Unit tests for game module."""

import pytest
from src.game import Game, create_game
from src.bot import Bot, RandomAI, GreedyAI, DefensiveAI, HunterAI
from src.reporter import GameSummary


class TestGame:
    """Tests for Game class."""
    
    def test_game_creation_default(self):
        """Test creating game with defaults.

        Verifies that a Game instance created without arguments
        has the expected default configuration values.
        """
        game = Game()
        assert game.arena_width == 10
        assert game.arena_height == 10
        assert game.turn_delay == 0.0
        assert game.max_turns == 1000
        assert game.visualize is True
    
    def test_game_creation_custom(self):
        """Test creating game with custom settings.

        Verifies that custom configuration values passed to
        the Game constructor are properly applied.
        """
        game = Game(
            arena_width=20,
            arena_height=15,
            turn_delay=0.5,
            max_turns=500,
            visualize=False,
            verbose=True,
        )
        assert game.arena_width == 20
        assert game.arena_height == 15
        assert game.turn_delay == 0.5
        assert game.max_turns == 500
        assert game.visualize is False
    
    def test_game_add_bot(self):
        """Test adding a bot to game.

        Verifies that a bot can be added to the game with a
        specified name and is properly registered in the arena.
        """
        game = Game(arena_width=10, arena_height=10)
        
        bot = game.add_bot(name="TestBot")
        assert bot is not None
        assert bot.name == "TestBot"
        assert len(game.arena.bots) == 1
    
    def test_game_add_bot_auto_name(self):
        """Test adding bot with auto-generated name.

        Verifies that bots added without a name receive an
        auto-generated name from the default bot names list.
        """
        game = Game(arena_width=10, arena_height=10)
        
        bot = game.add_bot()
        assert bot.name in game.DEFAULT_BOT_NAMES
    
    def test_game_add_bot_custom_stats(self):
        """Test adding bot with custom stats.

        Verifies that bots can be created with custom health,
        attack damage, and attack range values.
        """
        game = Game(arena_width=10, arena_height=10)
        
        bot = game.add_bot(
            name="Custom",
            health=200,
            attack_damage=50,
            attack_range=3,
        )
        assert bot.health == 200
        assert bot.attack_damage == 50
        assert bot.attack_range == 3
    
    def test_game_add_bot_with_ai(self):
        """Test adding bot with specific AI.

        Verifies that a bot can be created with a custom
        AI strategy that controls its behavior.
        """
        game = Game(arena_width=10, arena_height=10)
        ai = GreedyAI()
        
        bot = game.add_bot(name="Greedy", ai_strategy=ai)
        assert bot.ai_strategy == ai
    
    def test_game_add_bots_multiple(self):
        """Test adding multiple bots.

        Verifies that multiple bots can be added at once
        using the add_bots method.
        """
        game = Game(arena_width=10, arena_height=10)
        
        bots = game.add_bots(4)
        assert len(bots) == 4
        assert len(game.arena.bots) == 4
    
    def test_game_add_bots_with_strategies(self):
        """Test adding bots with specific strategies.

        Verifies that AI strategies are cycled through when
        adding multiple bots with a list of strategies.
        """
        game = Game(arena_width=10, arena_height=10)
        strategies = [RandomAI(), GreedyAI()]
        
        bots = game.add_bots(4, ai_strategies=strategies)
        assert len(bots) == 4
        # Strategies should cycle
        assert isinstance(bots[0].ai_strategy, RandomAI)
        assert isinstance(bots[1].ai_strategy, GreedyAI)
        assert isinstance(bots[2].ai_strategy, RandomAI)
        assert isinstance(bots[3].ai_strategy, GreedyAI)
    
    def test_game_setup_with_obstacles(self):
        """Test game setup with obstacles.

        Verifies that the specified number of obstacles are
        created in the arena during game setup.
        """
        game = Game(arena_width=10, arena_height=10, obstacle_count=5)
        game.setup()
        
        assert len(game.arena.obstacles) == 5
    
    def test_game_run_returns_summary(self):
        """Test running game returns summary.

        Verifies that running a game returns a GameSummary
        object with valid turn count data.
        """
        game = Game(
            arena_width=10,
            arena_height=10,
            visualize=False,
            seed=42,
        )
        game.add_bots(2)
        
        summary = game.run()
        
        assert isinstance(summary, GameSummary)
        assert summary.total_turns > 0
    
    def test_game_run_has_winner_or_tie(self):
        """Test game ends with winner or tie.

        Verifies that a completed game has either a declared
        winner or ends in a tie.
        """
        game = Game(
            arena_width=10,
            arena_height=10,
            visualize=False,
            max_turns=50,
            seed=42,
        )
        game.add_bots(2)
        
        summary = game.run()
        
        # Either has a winner or is a tie
        assert summary.winner is not None or summary.is_tie
    
    def test_game_run_with_powerups(self):
        """Test running game with power-ups enabled.

        Verifies that a game with power-ups enabled runs
        to completion without errors.
        """
        game = Game(
            arena_width=10,
            arena_height=10,
            visualize=False,
            enable_powerups=True,
            powerup_spawn_rate=1.0,  # Always spawn
            max_turns=10,
            seed=42,
        )
        game.add_bots(2)
        
        summary = game.run()
        
        # Game should complete
        assert summary.total_turns > 0
    
    def test_game_respects_max_turns(self):
        """Test game respects max turns limit.

        Verifies that the game ends when the maximum turn
        limit is reached, even if no winner is determined.
        """
        game = Game(
            arena_width=10,
            arena_height=10,
            visualize=False,
            max_turns=5,
            seed=42,
        )
        # Use defensive AI to make game last longer
        game.add_bots(2, ai_strategies=[DefensiveAI(preferred_distance=5)])
        
        summary = game.run()
        
        assert summary.total_turns <= 5
    
    def test_game_single_bot_wins_immediately(self):
        """Test game with single bot ends immediately.

        Verifies that a game with only one bot ends after
        one turn with that bot declared as the winner.
        """
        game = Game(
            arena_width=10,
            arena_height=10,
            visualize=False,
        )
        game.add_bot(name="Solo")
        
        summary = game.run()
        
        assert summary.winner == "Solo"
        assert summary.total_turns == 1
    
    def test_game_with_seed_reproducible(self):
        """Test game with same seed produces same result.

        Verifies that games initialized with the same random seed
        produce identical outcomes for reproducibility.
        """
        def run_game(seed):
            """Run a game with specified seed.

            Args:
                seed: Random seed for game initialization.

            Returns:
                GameSummary: The summary of the completed game.
            """
            game = Game(
                arena_width=10,
                arena_height=10,
                visualize=False,
                seed=seed,
            )
            game.add_bots(2, ai_strategies=[RandomAI(seed=seed)])
            return game.run()
        
        summary1 = run_game(42)
        summary2 = run_game(42)
        
        assert summary1.total_turns == summary2.total_turns
        assert summary1.winner == summary2.winner


class TestCreateGame:
    """Tests for create_game factory function."""
    
    def test_create_game_default(self):
        """Test creating game with defaults.

        Verifies that create_game factory function creates a game
        with 4 bots and 10x10 arena by default.
        """
        game = create_game()
        assert len(game.arena.bots) == 4
        assert game.arena_width == 10
        assert game.arena_height == 10
    
    def test_create_game_custom_bots(self):
        """Test creating game with custom bot count.

        Verifies that create_game can create a game with
        a specified number of bots.
        """
        game = create_game(bot_count=6)
        assert len(game.arena.bots) == 6
    
    def test_create_game_custom_size(self):
        """Test creating game with custom arena size.

        Verifies that create_game can create a game with
        a custom square arena size.
        """
        game = create_game(arena_size=15)
        assert game.arena_width == 15
        assert game.arena_height == 15
    
    def test_create_game_with_options(self):
        """Test creating game with additional options.

        Verifies that create_game accepts and applies additional
        keyword arguments for game configuration.
        """
        game = create_game(
            bot_count=3,
            arena_size=20,
            visualize=False,
            verbose=True,
        )
        assert len(game.arena.bots) == 3
        assert game.arena_width == 20
        assert game.visualize is False


class TestGameIntegration:
    """Integration tests for complete game scenarios."""
    
    def test_full_game_greedy_vs_random(self):
        """Test full game between greedy and random AI.

        Verifies that a complete game between GreedyAI and
        RandomAI runs to completion with proper statistics.
        """
        game = Game(
            arena_width=5,
            arena_height=5,
            visualize=False,
            seed=42,
        )
        game.add_bot(name="Greedy", ai_strategy=GreedyAI())
        game.add_bot(name="Random", ai_strategy=RandomAI(seed=42))
        
        summary = game.run()
        
        assert summary.winner is not None or summary.is_tie
        assert summary.bot_count == 2
        assert len(summary.bot_stats) == 2
    
    def test_full_game_four_ai_types(self):
        """Test full game with all four AI types.

        Verifies that a game with all four AI types (Random, Greedy,
        Defensive, Hunter) runs to completion with combat occurring.
        """
        game = Game(
            arena_width=10,
            arena_height=10,
            visualize=False,
            seed=42,
        )
        game.add_bot(name="Random", ai_strategy=RandomAI(seed=42))
        game.add_bot(name="Greedy", ai_strategy=GreedyAI())
        game.add_bot(name="Defensive", ai_strategy=DefensiveAI())
        game.add_bot(name="Hunter", ai_strategy=HunterAI())
        
        summary = game.run()
        
        assert summary.bot_count == 4
        # At least one bot should have dealt damage
        total_damage = sum(s.damage_dealt for s in summary.bot_stats)
        assert total_damage > 0
    
    def test_game_with_obstacles_and_powerups(self):
        """Test game with obstacles and power-ups.

        Verifies that a game with both obstacles and power-ups
        enabled runs to completion correctly.
        """
        game = Game(
            arena_width=15,
            arena_height=15,
            visualize=False,
            enable_powerups=True,
            powerup_spawn_rate=0.5,
            obstacle_count=10,
            max_turns=50,
            seed=42,
        )
        game.add_bots(4)
        
        summary = game.run()
        
        assert summary.total_turns > 0
        assert len(game.arena.obstacles) == 10
    
    def test_game_stats_tracking(self):
        """Test that game properly tracks statistics.

        Verifies that bot statistics (health, damage, moves, attacks)
        are properly tracked throughout the game.
        """
        game = Game(
            arena_width=5,
            arena_height=5,
            visualize=False,
            seed=42,
        )
        game.add_bots(2, ai_strategies=[GreedyAI()])
        
        summary = game.run()
        
        for stats in summary.bot_stats:
            assert stats.max_health >= stats.final_health
            assert stats.damage_dealt >= 0
            assert stats.damage_taken >= 0
            assert stats.moves_made >= 0
            assert stats.attacks_made >= 0
