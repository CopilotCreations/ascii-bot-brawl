"""Unit tests for bot module."""

import pytest
from src.bot import (
    Bot,
    Action,
    BotState,
    GameState,
    AIStrategy,
    RandomAI,
    GreedyAI,
    DefensiveAI,
    HunterAI,
    create_ai,
    AI_STRATEGIES,
)
from src.utils import Direction


class TestAction:
    """Tests for Action dataclass."""
    
    def test_move_action(self):
        """Test creating a move action.

        Verifies that a move action stores the correct action type,
        direction, and has no target.
        """
        action = Action(action_type="move", direction=Direction.UP)
        assert action.action_type == "move"
        assert action.direction == Direction.UP
        assert action.target is None
    
    def test_attack_action(self):
        """Test creating an attack action.

        Verifies that an attack action stores the correct action type,
        target position, and has no direction.
        """
        action = Action(action_type="attack", target=(5, 5))
        assert action.action_type == "attack"
        assert action.target == (5, 5)
        assert action.direction is None
    
    def test_wait_action(self):
        """Test creating a wait action.

        Verifies that a wait action stores the correct action type.
        """
        action = Action(action_type="wait")
        assert action.action_type == "wait"


class TestBotState:
    """Tests for BotState dataclass."""
    
    def test_bot_state_creation(self):
        """Test creating a bot state.

        Verifies that a BotState dataclass correctly stores all
        bot attributes including name, health, position, and alive status.
        """
        state = BotState(
            name="Test",
            health=100,
            max_health=100,
            position=(5, 5),
            facing=Direction.UP,
            attack_range=1,
            attack_damage=20,
            is_alive=True,
        )
        assert state.name == "Test"
        assert state.health == 100
        assert state.position == (5, 5)
        assert state.is_alive is True


class TestBot:
    """Tests for Bot class."""
    
    def test_bot_creation_default(self):
        """Test creating a bot with default values.

        Verifies that a Bot created with only a name has the expected
        default values for health, position, facing direction, and combat stats.
        """
        bot = Bot(name="TestBot")
        assert bot.name == "TestBot"
        assert bot.health == 100
        assert bot.max_health == 100
        assert bot.position == (0, 0)
        assert bot.facing == Direction.UP
        assert bot.attack_range == 1
        assert bot.attack_damage == 20
        assert bot.is_alive is True
    
    def test_bot_creation_custom(self):
        """Test creating a bot with custom values.

        Verifies that a Bot created with custom parameters correctly
        stores all provided values including custom health, position,
        facing direction, attack range, and damage.
        """
        bot = Bot(
            name="CustomBot",
            health=50,
            position=(5, 5),
            facing=Direction.RIGHT,
            attack_range=2,
            attack_damage=30,
        )
        assert bot.name == "CustomBot"
        assert bot.health == 50
        assert bot.max_health == 50
        assert bot.position == (5, 5)
        assert bot.facing == Direction.RIGHT
        assert bot.attack_range == 2
        assert bot.attack_damage == 30
    
    def test_bot_symbol(self):
        """Test bot symbol is first letter of name.

        Verifies that the symbol property returns the uppercase first
        letter of the bot's name regardless of original case.
        """
        bot = Bot(name="Alpha")
        assert bot.symbol == "A"
        
        bot2 = Bot(name="bravo")
        assert bot2.symbol == "B"
    
    def test_bot_is_alive(self):
        """Test is_alive property.

        Verifies that is_alive returns True when health is positive
        and False when health is zero or negative.
        """
        bot = Bot(name="Test", health=100)
        assert bot.is_alive is True
        
        bot.health = 0
        assert bot.is_alive is False
        
        bot.health = -10
        assert bot.is_alive is False
    
    def test_bot_take_damage(self):
        """Test taking damage.

        Verifies that take_damage reduces health by the specified amount
        and returns the actual damage dealt.
        """
        bot = Bot(name="Test", health=100)
        
        actual = bot.take_damage(30)
        assert actual == 30
        assert bot.health == 70
        assert bot.damage_taken == 30
    
    def test_bot_take_lethal_damage(self):
        """Test taking lethal damage.

        Verifies that damage exceeding current health is capped at current
        health and results in the bot dying (is_alive becomes False).
        """
        bot = Bot(name="Test", health=50)
        
        actual = bot.take_damage(100)
        assert actual == 50  # Capped at current health
        assert bot.health == 0
        assert bot.is_alive is False
    
    def test_bot_move_valid(self):
        """Test valid movement.

        Verifies that moving in a valid direction updates position,
        facing direction, and increments the moves counter.
        """
        bot = Bot(name="Test", position=(5, 5))
        
        result = bot.move(Direction.UP, 10, 10)
        assert result is True
        assert bot.position == (5, 4)
        assert bot.facing == Direction.UP
        assert bot.moves_made == 1
    
    def test_bot_move_invalid_boundary(self):
        """Test movement blocked by boundary.

        Verifies that attempting to move outside arena boundaries fails
        and the bot's position remains unchanged.
        """
        bot = Bot(name="Test", position=(0, 0))
        
        result = bot.move(Direction.UP, 10, 10)
        assert result is False
        assert bot.position == (0, 0)
        
        result = bot.move(Direction.LEFT, 10, 10)
        assert result is False
        assert bot.position == (0, 0)
    
    def test_bot_can_attack_in_range(self):
        """Test can_attack for target in range.

        Verifies that can_attack returns True for all adjacent positions
        when attack range is 1.
        """
        bot = Bot(name="Test", position=(5, 5), attack_range=1)
        
        assert bot.can_attack((5, 4)) is True
        assert bot.can_attack((5, 6)) is True
        assert bot.can_attack((4, 5)) is True
        assert bot.can_attack((6, 5)) is True
    
    def test_bot_can_attack_out_of_range(self):
        """Test can_attack for target out of range.

        Verifies that can_attack returns False for positions beyond
        the bot's attack range.
        """
        bot = Bot(name="Test", position=(5, 5), attack_range=1)
        
        assert bot.can_attack((5, 3)) is False
        assert bot.can_attack((7, 5)) is False
        assert bot.can_attack((0, 0)) is False
    
    def test_bot_can_attack_extended_range(self):
        """Test can_attack with extended range.

        Verifies that can_attack correctly handles extended attack ranges
        using Manhattan distance calculation.
        """
        bot = Bot(name="Test", position=(5, 5), attack_range=3)
        
        assert bot.can_attack((5, 2)) is True
        assert bot.can_attack((8, 5)) is True
        assert bot.can_attack((6, 6)) is True  # Manhattan distance 2
    
    def test_bot_get_state(self):
        """Test getting bot state snapshot.

        Verifies that get_state returns a BotState dataclass with
        accurate copies of all bot attributes.
        """
        bot = Bot(name="Test", health=80, position=(3, 4))
        
        state = bot.get_state()
        assert isinstance(state, BotState)
        assert state.name == "Test"
        assert state.health == 80
        assert state.position == (3, 4)
        assert state.is_alive is True
    
    def test_bot_repr(self):
        """Test bot string representation.

        Verifies that the __repr__ method returns a string containing
        the bot's name and health for debugging purposes.
        """
        bot = Bot(name="Test", health=80, position=(3, 4))
        repr_str = repr(bot)
        assert "Test" in repr_str
        assert "80" in repr_str


class TestRandomAI:
    """Tests for RandomAI strategy."""
    
    def test_random_ai_creation(self):
        """Test creating random AI.

        Verifies that a RandomAI instance can be created successfully.
        """
        ai = RandomAI()
        assert ai is not None
    
    def test_random_ai_with_seed(self):
        """Test random AI with seed for reproducibility.

        Verifies that two RandomAI instances with the same seed produce
        identical decisions for the same game state.
        """
        ai1 = RandomAI(seed=42)
        ai2 = RandomAI(seed=42)
        
        state = GameState(
            arena_width=10,
            arena_height=10,
            current_bot=BotState(
                name="Test",
                health=100,
                max_health=100,
                position=(5, 5),
                facing=Direction.UP,
                attack_range=1,
                attack_damage=20,
                is_alive=True,
            ),
            other_bots=[],
        )
        
        action1 = ai1.decide(state)
        action2 = ai2.decide(state)
        
        assert action1.action_type == action2.action_type
    
    def test_random_ai_returns_action(self):
        """Test that random AI returns valid action.

        Verifies that the decide method returns an Action instance
        with a valid action type (move, attack, or wait).
        """
        ai = RandomAI(seed=42)
        
        state = GameState(
            arena_width=10,
            arena_height=10,
            current_bot=BotState(
                name="Test",
                health=100,
                max_health=100,
                position=(5, 5),
                facing=Direction.UP,
                attack_range=1,
                attack_damage=20,
                is_alive=True,
            ),
            other_bots=[],
        )
        
        action = ai.decide(state)
        assert isinstance(action, Action)
        assert action.action_type in ["move", "attack", "wait"]


class TestGreedyAI:
    """Tests for GreedyAI strategy."""
    
    def test_greedy_ai_attacks_in_range(self):
        """Test greedy AI attacks when enemy in range.

        Verifies that GreedyAI chooses to attack when an enemy bot
        is within attack range.
        """
        ai = GreedyAI()
        
        state = GameState(
            arena_width=10,
            arena_height=10,
            current_bot=BotState(
                name="Test",
                health=100,
                max_health=100,
                position=(5, 5),
                facing=Direction.UP,
                attack_range=1,
                attack_damage=20,
                is_alive=True,
            ),
            other_bots=[
                BotState(
                    name="Enemy",
                    health=50,
                    max_health=100,
                    position=(5, 4),
                    facing=Direction.DOWN,
                    attack_range=1,
                    attack_damage=20,
                    is_alive=True,
                )
            ],
        )
        
        action = ai.decide(state)
        assert action.action_type == "attack"
        assert action.target == (5, 4)
    
    def test_greedy_ai_moves_towards_enemy(self):
        """Test greedy AI moves towards enemy when out of range.

        Verifies that GreedyAI chooses to move toward the nearest enemy
        when no enemies are within attack range.
        """
        ai = GreedyAI()
        
        state = GameState(
            arena_width=10,
            arena_height=10,
            current_bot=BotState(
                name="Test",
                health=100,
                max_health=100,
                position=(0, 0),
                facing=Direction.UP,
                attack_range=1,
                attack_damage=20,
                is_alive=True,
            ),
            other_bots=[
                BotState(
                    name="Enemy",
                    health=50,
                    max_health=100,
                    position=(5, 5),
                    facing=Direction.DOWN,
                    attack_range=1,
                    attack_damage=20,
                    is_alive=True,
                )
            ],
        )
        
        action = ai.decide(state)
        assert action.action_type == "move"
        assert action.direction in [Direction.RIGHT, Direction.DOWN]
    
    def test_greedy_ai_waits_no_enemies(self):
        """Test greedy AI waits when no enemies.

        Verifies that GreedyAI chooses to wait when there are no
        enemy bots present in the game state.
        """
        ai = GreedyAI()
        
        state = GameState(
            arena_width=10,
            arena_height=10,
            current_bot=BotState(
                name="Test",
                health=100,
                max_health=100,
                position=(5, 5),
                facing=Direction.UP,
                attack_range=1,
                attack_damage=20,
                is_alive=True,
            ),
            other_bots=[],
        )
        
        action = ai.decide(state)
        assert action.action_type == "wait"


class TestDefensiveAI:
    """Tests for DefensiveAI strategy."""
    
    def test_defensive_ai_attacks_in_range(self):
        """Test defensive AI attacks when enemy in range.

        Verifies that DefensiveAI chooses to attack when an enemy bot
        is within attack range.
        """
        ai = DefensiveAI()
        
        state = GameState(
            arena_width=10,
            arena_height=10,
            current_bot=BotState(
                name="Test",
                health=100,
                max_health=100,
                position=(5, 5),
                facing=Direction.UP,
                attack_range=1,
                attack_damage=20,
                is_alive=True,
            ),
            other_bots=[
                BotState(
                    name="Enemy",
                    health=50,
                    max_health=100,
                    position=(5, 4),
                    facing=Direction.DOWN,
                    attack_range=1,
                    attack_damage=20,
                    is_alive=True,
                )
            ],
        )
        
        action = ai.decide(state)
        assert action.action_type == "attack"
    
    def test_defensive_ai_targets_weakest(self):
        """Test defensive AI targets weakest enemy in range.

        Verifies that DefensiveAI prioritizes attacking the enemy with
        the lowest health when multiple enemies are in range.
        """
        ai = DefensiveAI()
        
        state = GameState(
            arena_width=10,
            arena_height=10,
            current_bot=BotState(
                name="Test",
                health=100,
                max_health=100,
                position=(5, 5),
                facing=Direction.UP,
                attack_range=1,
                attack_damage=20,
                is_alive=True,
            ),
            other_bots=[
                BotState(
                    name="Strong",
                    health=100,
                    max_health=100,
                    position=(5, 4),
                    facing=Direction.DOWN,
                    attack_range=1,
                    attack_damage=20,
                    is_alive=True,
                ),
                BotState(
                    name="Weak",
                    health=20,
                    max_health=100,
                    position=(4, 5),
                    facing=Direction.RIGHT,
                    attack_range=1,
                    attack_damage=20,
                    is_alive=True,
                ),
            ],
        )
        
        action = ai.decide(state)
        assert action.action_type == "attack"
        assert action.target == (4, 5)  # Weak enemy position


class TestHunterAI:
    """Tests for HunterAI strategy."""
    
    def test_hunter_ai_attacks_weakest(self):
        """Test hunter AI attacks weakest enemy when in range.

        Verifies that HunterAI prioritizes attacking the enemy with
        the lowest health when within attack range.
        """
        ai = HunterAI()
        
        state = GameState(
            arena_width=10,
            arena_height=10,
            current_bot=BotState(
                name="Test",
                health=100,
                max_health=100,
                position=(5, 5),
                facing=Direction.UP,
                attack_range=2,
                attack_damage=20,
                is_alive=True,
            ),
            other_bots=[
                BotState(
                    name="Strong",
                    health=100,
                    max_health=100,
                    position=(5, 3),
                    facing=Direction.DOWN,
                    attack_range=1,
                    attack_damage=20,
                    is_alive=True,
                ),
                BotState(
                    name="Weak",
                    health=10,
                    max_health=100,
                    position=(5, 7),
                    facing=Direction.UP,
                    attack_range=1,
                    attack_damage=20,
                    is_alive=True,
                ),
            ],
        )
        
        action = ai.decide(state)
        assert action.action_type == "attack"
        assert action.target == (5, 7)  # Weak enemy position
    
    def test_hunter_ai_moves_towards_weakest(self):
        """Test hunter AI moves towards weakest enemy.

        Verifies that HunterAI chooses to move toward the weakest enemy
        when no enemies are within attack range.
        """
        ai = HunterAI()
        
        state = GameState(
            arena_width=10,
            arena_height=10,
            current_bot=BotState(
                name="Test",
                health=100,
                max_health=100,
                position=(0, 0),
                facing=Direction.UP,
                attack_range=1,
                attack_damage=20,
                is_alive=True,
            ),
            other_bots=[
                BotState(
                    name="Strong",
                    health=100,
                    max_health=100,
                    position=(2, 2),
                    facing=Direction.DOWN,
                    attack_range=1,
                    attack_damage=20,
                    is_alive=True,
                ),
                BotState(
                    name="Weak",
                    health=10,
                    max_health=100,
                    position=(5, 0),
                    facing=Direction.UP,
                    attack_range=1,
                    attack_damage=20,
                    is_alive=True,
                ),
            ],
        )
        
        action = ai.decide(state)
        assert action.action_type == "move"
        assert action.direction == Direction.RIGHT


class TestCreateAI:
    """Tests for create_ai factory function."""
    
    def test_create_random_ai(self):
        """Test creating random AI by name.

        Verifies that create_ai factory returns a RandomAI instance
        when called with 'random' strategy name.
        """
        ai = create_ai("random")
        assert isinstance(ai, RandomAI)
    
    def test_create_greedy_ai(self):
        """Test creating greedy AI by name.

        Verifies that create_ai factory returns a GreedyAI instance
        when called with 'greedy' strategy name.
        """
        ai = create_ai("greedy")
        assert isinstance(ai, GreedyAI)
    
    def test_create_defensive_ai(self):
        """Test creating defensive AI by name.

        Verifies that create_ai factory returns a DefensiveAI instance
        when called with 'defensive' strategy name.
        """
        ai = create_ai("defensive")
        assert isinstance(ai, DefensiveAI)
    
    def test_create_hunter_ai(self):
        """Test creating hunter AI by name.

        Verifies that create_ai factory returns a HunterAI instance
        when called with 'hunter' strategy name.
        """
        ai = create_ai("hunter")
        assert isinstance(ai, HunterAI)
    
    def test_create_unknown_ai_raises(self):
        """Test creating unknown AI raises ValueError.

        Verifies that create_ai raises a ValueError with a descriptive
        message when called with an unrecognized strategy name.
        """
        with pytest.raises(ValueError) as exc_info:
            create_ai("unknown")
        assert "Unknown AI strategy" in str(exc_info.value)
    
    def test_ai_strategies_dict(self):
        """Test AI_STRATEGIES contains all strategies.

        Verifies that the AI_STRATEGIES dictionary contains entries
        for all available AI strategy types.
        """
        assert "random" in AI_STRATEGIES
        assert "greedy" in AI_STRATEGIES
        assert "defensive" in AI_STRATEGIES
        assert "hunter" in AI_STRATEGIES
