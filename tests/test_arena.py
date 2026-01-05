"""Unit tests for arena module."""

import pytest
from src.arena import Arena, Obstacle, PowerUp
from src.bot import Bot, RandomAI
from src.utils import Direction


class TestObstacle:
    """Tests for Obstacle dataclass."""
    
    def test_obstacle_creation(self):
        """Test creating an obstacle with default values.

        Creates an obstacle at a specific position and verifies that
        default values are applied correctly for symbol and destructibility.
        """
        obstacle = Obstacle(position=(5, 5))
        assert obstacle.position == (5, 5)
        assert obstacle.symbol == "#"
        assert obstacle.destructible is False
    
    def test_obstacle_custom(self):
        """Test creating a custom obstacle with specified values.

        Creates an obstacle with custom symbol, destructibility, and health
        to verify all parameters are correctly assigned.
        """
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
        """Test creating a power-up with default values.

        Creates a health power-up and verifies that position, type,
        and default symbol are correctly assigned.
        """
        powerup = PowerUp(position=(5, 5), powerup_type="health")
        assert powerup.position == (5, 5)
        assert powerup.powerup_type == "health"
        assert powerup.symbol == "+"
    
    def test_powerup_custom(self):
        """Test creating a custom power-up with specified values.

        Creates a damage power-up with custom value and symbol
        to verify all parameters are correctly assigned.
        """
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
        """Test creating arena with default values.

        Creates an arena without parameters and verifies default
        dimensions and empty collections for bots, obstacles, and powerups.
        """
        arena = Arena()
        assert arena.width == 10
        assert arena.height == 10
        assert len(arena.bots) == 0
        assert len(arena.obstacles) == 0
        assert len(arena.powerups) == 0
    
    def test_arena_creation_custom(self):
        """Test creating arena with custom dimensions.

        Creates an arena with specified width and height and verifies
        the dimensions are correctly assigned.
        """
        arena = Arena(width=20, height=15)
        assert arena.width == 20
        assert arena.height == 15
    
    def test_arena_add_bot(self):
        """Test adding a bot to the arena at a valid position.

        Creates a bot at a valid position and adds it to the arena,
        verifying the operation succeeds and the bot is in the arena.
        """
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(5, 5))
        
        result = arena.add_bot(bot)
        assert result is True
        assert len(arena.bots) == 1
        assert bot in arena.bots
    
    def test_arena_add_bot_invalid_position(self):
        """Test adding a bot at an invalid position fails.

        Attempts to add a bot at a position outside the arena bounds
        and verifies the operation fails with the bot not added.
        """
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(15, 15))
        
        result = arena.add_bot(bot)
        assert result is False
        assert len(arena.bots) == 0
    
    def test_arena_add_bot_occupied_position(self):
        """Test adding a bot at an already occupied position fails.

        Attempts to add a second bot at the same position as an existing bot
        and verifies the operation fails with only the first bot in the arena.
        """
        arena = Arena(width=10, height=10)
        bot1 = Bot(name="First", position=(5, 5))
        bot2 = Bot(name="Second", position=(5, 5))
        
        arena.add_bot(bot1)
        result = arena.add_bot(bot2)
        
        assert result is False
        assert len(arena.bots) == 1
    
    def test_arena_add_bot_at_random_position(self):
        """Test adding a bot at a random available position.

        Adds a bot without specifying a position and verifies it is placed
        at a valid random position within the arena bounds.
        """
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test")
        
        result = arena.add_bot_at_random_position(bot)
        assert result is True
        assert len(arena.bots) == 1
        assert 0 <= bot.position[0] < 10
        assert 0 <= bot.position[1] < 10
    
    def test_arena_remove_bot(self):
        """Test removing a bot from the arena.

        Adds a bot to the arena, then removes it and verifies
        the operation succeeds with the arena empty afterwards.
        """
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(5, 5))
        arena.add_bot(bot)
        
        result = arena.remove_bot(bot)
        assert result is True
        assert len(arena.bots) == 0
    
    def test_arena_remove_bot_not_present(self):
        """Test removing a bot that is not in the arena fails.

        Attempts to remove a bot that was never added to the arena
        and verifies the operation returns False.
        """
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(5, 5))
        
        result = arena.remove_bot(bot)
        assert result is False
    
    def test_arena_get_bot_at(self):
        """Test getting a bot at a specific position.

        Adds a bot to the arena and retrieves it by position,
        verifying the correct bot is returned.
        """
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(5, 5))
        arena.add_bot(bot)
        
        result = arena.get_bot_at((5, 5))
        assert result == bot
    
    def test_arena_get_bot_at_empty(self):
        """Test getting a bot at an empty position returns None.

        Queries for a bot at a position with no bot present
        and verifies None is returned.
        """
        arena = Arena(width=10, height=10)
        
        result = arena.get_bot_at((5, 5))
        assert result is None
    
    def test_arena_get_alive_bots(self):
        """Test getting only alive bots from the arena.

        Adds both alive and dead bots to the arena and verifies
        only the alive bots are returned by get_alive_bots.
        """
        arena = Arena(width=10, height=10)
        bot1 = Bot(name="Alive", position=(1, 1))
        bot2 = Bot(name="Dead", position=(2, 2), health=0)
        
        arena.add_bot(bot1)
        arena.add_bot(bot2)
        
        alive = arena.get_alive_bots()
        assert len(alive) == 1
        assert bot1 in alive
    
    def test_arena_is_position_valid(self):
        """Test position validation for arena boundaries.

        Tests various positions including corners, edges, and out-of-bounds
        coordinates to verify boundary checking works correctly.
        """
        arena = Arena(width=10, height=10)
        
        assert arena.is_position_valid((0, 0)) is True
        assert arena.is_position_valid((9, 9)) is True
        assert arena.is_position_valid((10, 10)) is False
        assert arena.is_position_valid((-1, 0)) is False
    
    def test_arena_is_position_occupied_by_bot(self):
        """Test checking if a position is occupied by a bot.

        Adds a bot to the arena and verifies that its position is marked
        as occupied while adjacent positions are not.
        """
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(5, 5))
        arena.add_bot(bot)
        
        assert arena.is_position_occupied((5, 5)) is True
        assert arena.is_position_occupied((5, 6)) is False
    
    def test_arena_is_position_occupied_by_obstacle(self):
        """Test checking if a position is occupied by an obstacle.

        Creates an arena with an obstacle and verifies that its position
        is marked as occupied while adjacent positions are not.
        """
        arena = Arena(
            width=10,
            height=10,
            obstacles=[Obstacle(position=(3, 3))],
        )
        
        assert arena.is_position_occupied((3, 3)) is True
        assert arena.is_position_occupied((3, 4)) is False
    
    def test_arena_get_available_positions(self):
        """Test getting all available (unoccupied) positions in the arena.

        Creates a small arena with one bot and verifies that all positions
        except the bot's position are returned as available.
        """
        arena = Arena(width=3, height=3)
        bot = Bot(name="Test", position=(1, 1))
        arena.add_bot(bot)
        
        available = arena.get_available_positions()
        assert len(available) == 8  # 9 - 1 occupied
        assert (1, 1) not in available
    
    def test_arena_spawn_random_powerup(self):
        """Test spawning a random power-up of a specified type.

        Spawns a health power-up at a random position and verifies
        it is created with the correct type and added to the arena.
        """
        arena = Arena(width=10, height=10)
        
        powerup = arena.spawn_random_powerup("health")
        assert powerup is not None
        assert powerup.powerup_type == "health"
        assert len(arena.powerups) == 1
    
    def test_arena_get_powerup_at(self):
        """Test getting a power-up at a specific position.

        Adds a power-up to the arena and verifies it can be retrieved
        by position, while querying an empty position returns None.
        """
        arena = Arena(width=10, height=10)
        powerup = PowerUp(position=(5, 5), powerup_type="health")
        arena.powerups.append(powerup)
        
        result = arena.get_powerup_at((5, 5))
        assert result == powerup
        
        result = arena.get_powerup_at((0, 0))
        assert result is None
    
    def test_arena_remove_powerup(self):
        """Test removing a power-up from the arena.

        Adds a power-up to the arena, then removes it and verifies
        the arena has no power-ups remaining.
        """
        arena = Arena(width=10, height=10)
        powerup = PowerUp(position=(5, 5), powerup_type="health")
        arena.powerups.append(powerup)
        
        arena.remove_powerup(powerup)
        assert len(arena.powerups) == 0
    
    def test_arena_add_random_obstacles(self):
        """Test adding multiple random obstacles to the arena.

        Adds a specified number of obstacles at random positions and
        verifies all obstacles were added successfully.
        """
        arena = Arena(width=10, height=10)
        
        added = arena.add_random_obstacles(5)
        assert added == 5
        assert len(arena.obstacles) == 5
    
    def test_arena_move_bot(self):
        """Test moving a bot in a valid direction within the arena.

        Moves a bot upward and verifies the operation succeeds
        with the bot's position updated correctly.
        """
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(5, 5))
        arena.add_bot(bot)
        
        result = arena.move_bot(bot, Direction.UP)
        assert result is True
        assert bot.position == (5, 4)
    
    def test_arena_move_bot_blocked_by_boundary(self):
        """Test that moving a bot outside arena boundaries fails.

        Attempts to move a bot at the edge of the arena outside the bounds
        and verifies the move fails with position unchanged.
        """
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(0, 0))
        arena.add_bot(bot)
        
        result = arena.move_bot(bot, Direction.UP)
        assert result is False
        assert bot.position == (0, 0)
    
    def test_arena_move_bot_blocked_by_other_bot(self):
        """Test that moving a bot into another bot's position fails.

        Attempts to move a bot into a position occupied by another bot
        and verifies the move fails with position unchanged.
        """
        arena = Arena(width=10, height=10)
        bot1 = Bot(name="First", position=(5, 5))
        bot2 = Bot(name="Second", position=(5, 4))
        arena.add_bot(bot1)
        arena.add_bot(bot2)
        
        result = arena.move_bot(bot1, Direction.UP)
        assert result is False
        assert bot1.position == (5, 5)
    
    def test_arena_process_attack(self):
        """Test processing a successful attack on a target.

        Has an attacker attack an adjacent target and verifies the target
        takes damage and the attacker's damage_dealt is updated.
        """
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
        """Test that an attack fails when the target is out of range.

        Attempts to attack a target beyond the attacker's attack range
        and verifies the attack fails with no damage dealt.
        """
        arena = Arena(width=10, height=10)
        attacker = Bot(name="Attacker", position=(0, 0), attack_range=1)
        target = Bot(name="Target", position=(5, 5))
        arena.add_bot(attacker)
        arena.add_bot(target)
        
        result = arena.process_attack(attacker, (5, 5))
        assert result is None
        assert target.health == 100
    
    def test_arena_process_attack_empty_position(self):
        """Test that an attack on an empty position returns None.

        Attempts to attack a position with no bot present
        and verifies the attack returns None.
        """
        arena = Arena(width=10, height=10)
        attacker = Bot(name="Attacker", position=(5, 5))
        arena.add_bot(attacker)
        
        result = arena.process_attack(attacker, (5, 4))
        assert result is None
    
    def test_arena_process_attack_kill(self):
        """Test that an attack killing a target updates stats correctly.

        Attacks a low-health target with lethal damage and verifies
        the target dies and the attacker's kill count increases.
        """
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
        """Test that collecting a health power-up restores bot health.

        Places a bot on a health power-up and verifies the bot's health
        is restored and the power-up is removed from the arena.
        """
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
        """Test that collecting a damage power-up increases attack damage.

        Places a bot on a damage power-up and verifies the bot's
        attack_damage is increased by the power-up value.
        """
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(5, 5), attack_damage=20)
        arena.add_bot(bot)
        
        powerup = PowerUp(position=(5, 5), powerup_type="damage", value=10)
        arena.powerups.append(powerup)
        
        result = arena.check_powerups(bot)
        assert result == powerup
        assert bot.attack_damage == 30
    
    def test_arena_check_powerups_range(self):
        """Test that collecting a range power-up increases attack range.

        Places a bot on a range power-up and verifies the bot's
        attack_range is increased by the power-up value.
        """
        arena = Arena(width=10, height=10)
        bot = Bot(name="Test", position=(5, 5), attack_range=1)
        arena.add_bot(bot)
        
        powerup = PowerUp(position=(5, 5), powerup_type="range", value=1)
        arena.powerups.append(powerup)
        
        result = arena.check_powerups(bot)
        assert result == powerup
        assert bot.attack_range == 2
    
    def test_arena_get_game_state(self):
        """Test getting the game state from a specific bot's perspective.

        Creates an arena with multiple bots and verifies the game state
        contains correct arena dimensions and separates current from other bots.
        """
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
        """Test rendering an empty arena produces correct output.

        Renders a small empty arena and verifies it contains expected
        characters for empty cells and border elements.
        """
        arena = Arena(width=3, height=3)
        
        render = arena.render()
        assert "." in render
        assert "+" in render  # Border
        assert "-" in render  # Border
    
    def test_arena_render_with_bot(self):
        """Test rendering an arena with a bot shows the direction symbol.

        Renders an arena with a bot facing up and verifies the bot's
        direction symbol appears in the rendered output.
        """
        arena = Arena(width=3, height=3)
        bot = Bot(name="Test", position=(1, 1), facing=Direction.UP)
        arena.add_bot(bot)
        
        render = arena.render()
        assert "^" in render  # Direction symbol for UP
    
    def test_arena_render_with_obstacle(self):
        """Test rendering an arena with an obstacle shows its symbol.

        Renders an arena with an obstacle and verifies the obstacle's
        symbol appears in the rendered output.
        """
        arena = Arena(
            width=3,
            height=3,
            obstacles=[Obstacle(position=(1, 1))],
        )
        
        render = arena.render()
        assert "#" in render
    
    def test_arena_render_with_powerup(self):
        """Test rendering an arena with a power-up shows its symbol.

        Renders an arena with a health power-up and verifies the power-up's
        symbol appears in the rendered output.
        """
        arena = Arena(width=3, height=3)
        arena.powerups.append(PowerUp(position=(1, 1), powerup_type="health"))
        
        render = arena.render()
        assert "+" in render
    
    def test_arena_render_with_legend(self):
        """Test rendering an arena with legend includes bot and symbol info.

        Renders an arena with a bot including the legend and verifies
        the output contains legend header, bot name, and symbol explanations.
        """
        arena = Arena(width=3, height=3)
        bot = Bot(name="TestBot", position=(1, 1))
        arena.add_bot(bot)
        
        render = arena.render_with_legend()
        assert "Legend" in render
        assert "TestBot" in render
        assert "Empty" in render
