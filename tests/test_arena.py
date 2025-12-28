"""Unit tests for arena module."""

import pytest
from src.arena import Arena, Obstacle, PowerUp
from src.bot import Bot, RandomAI
from src.utils import Direction


class TestObstacle:
    """Tests for Obstacle dataclass."""
    
    def test_obstacle_creation(self):
        """Test creating an obstacle."""
        obstacle = Obstacle(position=(5, 5))
        assert obstacle.position == (5, 5)
        assert obstacle.symbol == "#"
        assert obstacle.destructible is False
    
    def test_obstacle_custom(self):
        """Test creating a custom obstacle."""
        obstacle = Obstacle(
            position=(3, 3),
            symbol="X",
            destructible=True,
            health=25,
        )
        assert obstacle.symbol == "X"
        assert obstacle.destructible is True
        assert obstacle.health == 25


class TestPowerUp:
    """Tests for PowerUp dataclass."""
    
    def test_powerup_creation(self):
        """Test creating a power-up."""
        powerup = PowerUp(position=(5, 5), powerup_type="health")
        assert powerup.position == (5, 5)
        assert powerup.powerup_type == "health"
        assert powerup.symbol == "+"
    
    def test_powerup_custom(self):
        """Test creating a custom power-up."""
        powerup = PowerUp(
            position=(2, 2),
            powerup_type="damage",
            value=50,
            symbol="!",
        )
        assert powerup.value == 50
        assert powerup.symbol == "!"


class TestArena:
    """Tests for Arena class."""
    
    def test_arena_creation_default(self):
        """Test creating arena with defaults."""
        arena = Arena()
        assert arena.width == 10
        assert arena.height == 10
        assert len(arena.bots) == 0
        assert len(arena.obstacles) == 0
        assert len(arena.powerups) == 0
    
    def test_arena_creation_custom(self):
        """Test creating arena with custom size."""
        arena = Arena(width=20, height=15)
        assert arena.width == 20
        assert arena.height == 15
    
    def test_arena_add_bot(self):
        """Test adding a bot to arena."""
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(5, 5))
        
        result = arena.add_bot(bot)
        assert result is True
        assert len(arena.bots) == 1
        assert bot in arena.bots
    
    def test_arena_add_bot_invalid_position(self):
        """Test adding bot at invalid position fails."""
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(15, 15))
        
        result = arena.add_bot(bot)
        assert result is False
        assert len(arena.bots) == 0
    
    def test_arena_add_bot_occupied_position(self):
        """Test adding bot at occupied position fails."""
        arena = Arena(width=10, height=10)
        bot1 = Bot(name="First", position=(5, 5))
        bot2 = Bot(name="Second", position=(5, 5))
        
        arena.add_bot(bot1)
        result = arena.add_bot(bot2)
        
        assert result is False
        assert len(arena.bots) == 1
    
    def test_arena_add_bot_at_random_position(self):
        """Test adding bot at random position."""
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test")
        
        result = arena.add_bot_at_random_position(bot)
        assert result is True
        assert len(arena.bots) == 1
        assert 0 <= bot.position[0] < 10
        assert 0 <= bot.position[1] < 10
    
    def test_arena_remove_bot(self):
        """Test removing a bot."""
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(5, 5))
        arena.add_bot(bot)
        
        result = arena.remove_bot(bot)
        assert result is True
        assert len(arena.bots) == 0
    
    def test_arena_remove_bot_not_present(self):
        """Test removing bot not in arena."""
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(5, 5))
        
        result = arena.remove_bot(bot)
        assert result is False
    
    def test_arena_get_bot_at(self):
        """Test getting bot at position."""
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(5, 5))
        arena.add_bot(bot)
        
        result = arena.get_bot_at((5, 5))
        assert result == bot
    
    def test_arena_get_bot_at_empty(self):
        """Test getting bot at empty position."""
        arena = Arena(width=10, height=10)
        
        result = arena.get_bot_at((5, 5))
        assert result is None
    
    def test_arena_get_alive_bots(self):
        """Test getting alive bots."""
        arena = Arena(width=10, height=10)
        bot1 = Bot(name="Alive", position=(1, 1))
        bot2 = Bot(name="Dead", position=(2, 2), health=0)
        
        arena.add_bot(bot1)
        arena.add_bot(bot2)
        
        alive = arena.get_alive_bots()
        assert len(alive) == 1
        assert bot1 in alive
    
    def test_arena_is_position_valid(self):
        """Test position validation."""
        arena = Arena(width=10, height=10)
        
        assert arena.is_position_valid((0, 0)) is True
        assert arena.is_position_valid((9, 9)) is True
        assert arena.is_position_valid((10, 10)) is False
        assert arena.is_position_valid((-1, 0)) is False
    
    def test_arena_is_position_occupied_by_bot(self):
        """Test position occupied by bot."""
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(5, 5))
        arena.add_bot(bot)
        
        assert arena.is_position_occupied((5, 5)) is True
        assert arena.is_position_occupied((5, 6)) is False
    
    def test_arena_is_position_occupied_by_obstacle(self):
        """Test position occupied by obstacle."""
        arena = Arena(
            width=10,
            height=10,
            obstacles=[Obstacle(position=(3, 3))],
        )
        
        assert arena.is_position_occupied((3, 3)) is True
        assert arena.is_position_occupied((3, 4)) is False
    
    def test_arena_get_available_positions(self):
        """Test getting available positions."""
        arena = Arena(width=3, height=3)
        bot = Bot(name="Test", position=(1, 1))
        arena.add_bot(bot)
        
        available = arena.get_available_positions()
        assert len(available) == 8  # 9 - 1 occupied
        assert (1, 1) not in available
    
    def test_arena_spawn_random_powerup(self):
        """Test spawning random power-up."""
        arena = Arena(width=10, height=10)
        
        powerup = arena.spawn_random_powerup("health")
        assert powerup is not None
        assert powerup.powerup_type == "health"
        assert len(arena.powerups) == 1
    
    def test_arena_get_powerup_at(self):
        """Test getting power-up at position."""
        arena = Arena(width=10, height=10)
        powerup = PowerUp(position=(5, 5), powerup_type="health")
        arena.powerups.append(powerup)
        
        result = arena.get_powerup_at((5, 5))
        assert result == powerup
        
        result = arena.get_powerup_at((0, 0))
        assert result is None
    
    def test_arena_remove_powerup(self):
        """Test removing power-up."""
        arena = Arena(width=10, height=10)
        powerup = PowerUp(position=(5, 5), powerup_type="health")
        arena.powerups.append(powerup)
        
        arena.remove_powerup(powerup)
        assert len(arena.powerups) == 0
    
    def test_arena_add_random_obstacles(self):
        """Test adding random obstacles."""
        arena = Arena(width=10, height=10)
        
        added = arena.add_random_obstacles(5)
        assert added == 5
        assert len(arena.obstacles) == 5
    
    def test_arena_move_bot(self):
        """Test moving bot in arena."""
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(5, 5))
        arena.add_bot(bot)
        
        result = arena.move_bot(bot, Direction.UP)
        assert result is True
        assert bot.position == (5, 4)
    
    def test_arena_move_bot_blocked_by_boundary(self):
        """Test moving bot blocked by boundary."""
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(0, 0))
        arena.add_bot(bot)
        
        result = arena.move_bot(bot, Direction.UP)
        assert result is False
        assert bot.position == (0, 0)
    
    def test_arena_move_bot_blocked_by_other_bot(self):
        """Test moving bot blocked by other bot."""
        arena = Arena(width=10, height=10)
        bot1 = Bot(name="First", position=(5, 5))
        bot2 = Bot(name="Second", position=(5, 4))
        arena.add_bot(bot1)
        arena.add_bot(bot2)
        
        result = arena.move_bot(bot1, Direction.UP)
        assert result is False
        assert bot1.position == (5, 5)
    
    def test_arena_process_attack(self):
        """Test processing an attack."""
        arena = Arena(width=10, height=10)
        attacker = Bot(name="Attacker", position=(5, 5), attack_damage=25)
        target = Bot(name="Target", position=(5, 4))
        arena.add_bot(attacker)
        arena.add_bot(target)
        
        result = arena.process_attack(attacker, (5, 4))
        assert result == target
        assert target.health == 75
        assert attacker.damage_dealt == 25
    
    def test_arena_process_attack_out_of_range(self):
        """Test attack fails when out of range."""
        arena = Arena(width=10, height=10)
        attacker = Bot(name="Attacker", position=(0, 0), attack_range=1)
        target = Bot(name="Target", position=(5, 5))
        arena.add_bot(attacker)
        arena.add_bot(target)
        
        result = arena.process_attack(attacker, (5, 5))
        assert result is None
        assert target.health == 100
    
    def test_arena_process_attack_empty_position(self):
        """Test attack on empty position."""
        arena = Arena(width=10, height=10)
        attacker = Bot(name="Attacker", position=(5, 5))
        arena.add_bot(attacker)
        
        result = arena.process_attack(attacker, (5, 4))
        assert result is None
    
    def test_arena_process_attack_kill(self):
        """Test attack that kills target."""
        arena = Arena(width=10, height=10)
        attacker = Bot(name="Attacker", position=(5, 5), attack_damage=100)
        target = Bot(name="Target", position=(5, 4), health=50)
        arena.add_bot(attacker)
        arena.add_bot(target)
        
        result = arena.process_attack(attacker, (5, 4))
        assert result == target
        assert target.is_alive is False
        assert attacker.kills == 1
    
    def test_arena_check_powerups_health(self):
        """Test collecting health power-up."""
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(5, 5), health=50)
        bot.max_health = 100
        arena.add_bot(bot)
        
        powerup = PowerUp(position=(5, 5), powerup_type="health", value=25)
        arena.powerups.append(powerup)
        
        result = arena.check_powerups(bot)
        assert result == powerup
        assert bot.health == 75
        assert len(arena.powerups) == 0
    
    def test_arena_check_powerups_damage(self):
        """Test collecting damage power-up."""
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(5, 5), attack_damage=20)
        arena.add_bot(bot)
        
        powerup = PowerUp(position=(5, 5), powerup_type="damage", value=10)
        arena.powerups.append(powerup)
        
        result = arena.check_powerups(bot)
        assert result == powerup
        assert bot.attack_damage == 30
    
    def test_arena_check_powerups_range(self):
        """Test collecting range power-up."""
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(5, 5), attack_range=1)
        arena.add_bot(bot)
        
        powerup = PowerUp(position=(5, 5), powerup_type="range", value=1)
        arena.powerups.append(powerup)
        
        result = arena.check_powerups(bot)
        assert result == powerup
        assert bot.attack_range == 2
    
    def test_arena_get_game_state(self):
        """Test getting game state for bot."""
        arena = Arena(width=10, height=10)
        bot1 = Bot(name="Current", position=(5, 5))
        bot2 = Bot(name="Other", position=(3, 3))
        arena.add_bot(bot1)
        arena.add_bot(bot2)
        
        state = arena.get_game_state(bot1)
        assert state.arena_width == 10
        assert state.arena_height == 10
        assert state.current_bot.name == "Current"
        assert len(state.other_bots) == 1
        assert state.other_bots[0].name == "Other"


class TestArenaRender:
    """Tests for Arena rendering."""
    
    def test_arena_render_empty(self):
        """Test rendering empty arena."""
        arena = Arena(width=3, height=3)
        
        render = arena.render()
        assert "." in render
        assert "+" in render  # Border
        assert "-" in render  # Border
    
    def test_arena_render_with_bot(self):
        """Test rendering arena with bot."""
        arena = Arena(width=3, height=3)
        bot = Bot(name="Test", position=(1, 1), facing=Direction.UP)
        arena.add_bot(bot)
        
        render = arena.render()
        assert "^" in render  # Direction symbol for UP
    
    def test_arena_render_with_obstacle(self):
        """Test rendering arena with obstacle."""
        arena = Arena(
            width=3,
            height=3,
            obstacles=[Obstacle(position=(1, 1))],
        )
        
        render = arena.render()
        assert "#" in render
    
    def test_arena_render_with_powerup(self):
        """Test rendering arena with power-up."""
        arena = Arena(width=3, height=3)
        arena.powerups.append(PowerUp(position=(1, 1), powerup_type="health"))
        
        render = arena.render()
        assert "+" in render
    
    def test_arena_render_with_legend(self):
        """Test rendering arena with legend."""
        arena = Arena(width=3, height=3)
        bot = Bot(name="TestBot", position=(1, 1))
        arena.add_bot(bot)
        
        render = arena.render_with_legend()
        assert "Legend" in render
        assert "TestBot" in render
        assert "Empty" in render
