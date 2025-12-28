"""Unit tests for utils module."""

import pytest
from src.utils import (
    Direction,
    DIRECTION_SYMBOLS,
    DIRECTION_VECTORS,
    manhattan_distance,
    euclidean_distance,
    is_valid_position,
    get_adjacent_positions,
    direction_to_target,
    clamp,
)


class TestDirection:
    """Tests for Direction enum."""
    
    def test_direction_values(self):
        """Test that all directions have correct values."""
        assert Direction.UP.value == "up"
        assert Direction.DOWN.value == "down"
        assert Direction.LEFT.value == "left"
        assert Direction.RIGHT.value == "right"
    
    def test_direction_symbols(self):
        """Test that all directions have symbols."""
        assert DIRECTION_SYMBOLS[Direction.UP] == "^"
        assert DIRECTION_SYMBOLS[Direction.DOWN] == "v"
        assert DIRECTION_SYMBOLS[Direction.LEFT] == "<"
        assert DIRECTION_SYMBOLS[Direction.RIGHT] == ">"
    
    def test_direction_vectors(self):
        """Test that all directions have correct vectors."""
        assert DIRECTION_VECTORS[Direction.UP] == (0, -1)
        assert DIRECTION_VECTORS[Direction.DOWN] == (0, 1)
        assert DIRECTION_VECTORS[Direction.LEFT] == (-1, 0)
        assert DIRECTION_VECTORS[Direction.RIGHT] == (1, 0)


class TestManhattanDistance:
    """Tests for manhattan_distance function."""
    
    def test_same_position(self):
        """Test distance between same position is 0."""
        assert manhattan_distance((5, 5), (5, 5)) == 0
    
    def test_horizontal_distance(self):
        """Test horizontal distance calculation."""
        assert manhattan_distance((0, 0), (5, 0)) == 5
        assert manhattan_distance((5, 0), (0, 0)) == 5
    
    def test_vertical_distance(self):
        """Test vertical distance calculation."""
        assert manhattan_distance((0, 0), (0, 5)) == 5
        assert manhattan_distance((0, 5), (0, 0)) == 5
    
    def test_diagonal_distance(self):
        """Test diagonal distance calculation."""
        assert manhattan_distance((0, 0), (3, 4)) == 7
        assert manhattan_distance((3, 4), (0, 0)) == 7
    
    def test_negative_coordinates(self):
        """Test with negative coordinates."""
        assert manhattan_distance((-2, -3), (2, 3)) == 10


class TestEuclideanDistance:
    """Tests for euclidean_distance function."""
    
    def test_same_position(self):
        """Test distance between same position is 0."""
        assert euclidean_distance((5, 5), (5, 5)) == 0.0
    
    def test_horizontal_distance(self):
        """Test horizontal distance calculation."""
        assert euclidean_distance((0, 0), (5, 0)) == 5.0
    
    def test_vertical_distance(self):
        """Test vertical distance calculation."""
        assert euclidean_distance((0, 0), (0, 5)) == 5.0
    
    def test_diagonal_distance(self):
        """Test diagonal distance (3-4-5 triangle)."""
        assert euclidean_distance((0, 0), (3, 4)) == 5.0


class TestIsValidPosition:
    """Tests for is_valid_position function."""
    
    def test_valid_position_center(self):
        """Test valid position in center."""
        assert is_valid_position(5, 5, 10, 10) is True
    
    def test_valid_position_origin(self):
        """Test valid position at origin."""
        assert is_valid_position(0, 0, 10, 10) is True
    
    def test_valid_position_edge(self):
        """Test valid position at edge."""
        assert is_valid_position(9, 9, 10, 10) is True
    
    def test_invalid_position_negative_x(self):
        """Test invalid position with negative x."""
        assert is_valid_position(-1, 5, 10, 10) is False
    
    def test_invalid_position_negative_y(self):
        """Test invalid position with negative y."""
        assert is_valid_position(5, -1, 10, 10) is False
    
    def test_invalid_position_beyond_width(self):
        """Test invalid position beyond width."""
        assert is_valid_position(10, 5, 10, 10) is False
    
    def test_invalid_position_beyond_height(self):
        """Test invalid position beyond height."""
        assert is_valid_position(5, 10, 10, 10) is False


class TestGetAdjacentPositions:
    """Tests for get_adjacent_positions function."""
    
    def test_center_position(self):
        """Test adjacent positions from center."""
        adjacent = get_adjacent_positions(5, 5, 10, 10)
        assert len(adjacent) == 4
        assert (5, 4) in adjacent  # UP
        assert (5, 6) in adjacent  # DOWN
        assert (4, 5) in adjacent  # LEFT
        assert (6, 5) in adjacent  # RIGHT
    
    def test_corner_position(self):
        """Test adjacent positions from corner."""
        adjacent = get_adjacent_positions(0, 0, 10, 10)
        assert len(adjacent) == 2
        assert (1, 0) in adjacent  # RIGHT
        assert (0, 1) in adjacent  # DOWN
    
    def test_edge_position(self):
        """Test adjacent positions from edge."""
        adjacent = get_adjacent_positions(0, 5, 10, 10)
        assert len(adjacent) == 3


class TestDirectionToTarget:
    """Tests for direction_to_target function."""
    
    def test_target_above(self):
        """Test direction to target above."""
        assert direction_to_target((5, 5), (5, 3)) == Direction.UP
    
    def test_target_below(self):
        """Test direction to target below."""
        assert direction_to_target((5, 5), (5, 7)) == Direction.DOWN
    
    def test_target_left(self):
        """Test direction to target on left."""
        assert direction_to_target((5, 5), (3, 5)) == Direction.LEFT
    
    def test_target_right(self):
        """Test direction to target on right."""
        assert direction_to_target((5, 5), (7, 5)) == Direction.RIGHT
    
    def test_target_diagonal_more_horizontal(self):
        """Test diagonal with larger horizontal difference."""
        assert direction_to_target((5, 5), (10, 6)) == Direction.RIGHT
    
    def test_target_diagonal_more_vertical(self):
        """Test diagonal with larger vertical difference."""
        assert direction_to_target((5, 5), (6, 10)) == Direction.DOWN
    
    def test_same_position(self):
        """Test same position returns default direction."""
        result = direction_to_target((5, 5), (5, 5))
        assert result == Direction.UP  # Default


class TestClamp:
    """Tests for clamp function."""
    
    def test_value_in_range(self):
        """Test value within range is unchanged."""
        assert clamp(5, 0, 10) == 5
    
    def test_value_below_min(self):
        """Test value below min is clamped."""
        assert clamp(-5, 0, 10) == 0
    
    def test_value_above_max(self):
        """Test value above max is clamped."""
        assert clamp(15, 0, 10) == 10
    
    def test_value_at_min(self):
        """Test value at min boundary."""
        assert clamp(0, 0, 10) == 0
    
    def test_value_at_max(self):
        """Test value at max boundary."""
        assert clamp(10, 0, 10) == 10
