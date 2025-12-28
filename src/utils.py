"""Utility functions for Battle Bots Simulator."""

from typing import Tuple, List
from enum import Enum


class Direction(Enum):
    """Enum representing cardinal directions."""
    UP = "up"
    DOWN = "down"
    LEFT = "left"
    RIGHT = "right"


# Direction symbols for ASCII visualization
DIRECTION_SYMBOLS = {
    Direction.UP: "^",
    Direction.DOWN: "v",
    Direction.LEFT: "<",
    Direction.RIGHT: ">",
}

# Direction vectors for movement
DIRECTION_VECTORS = {
    Direction.UP: (0, -1),
    Direction.DOWN: (0, 1),
    Direction.LEFT: (-1, 0),
    Direction.RIGHT: (1, 0),
}


def manhattan_distance(pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
    """
    Calculate Manhattan distance between two positions.
    
    Args:
        pos1: First position (x, y)
        pos2: Second position (x, y)
    
    Returns:
        Manhattan distance as integer
    """
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])


def euclidean_distance(pos1: Tuple[int, int], pos2: Tuple[int, int]) -> float:
    """
    Calculate Euclidean distance between two positions.
    
    Args:
        pos1: First position (x, y)
        pos2: Second position (x, y)
    
    Returns:
        Euclidean distance as float
    """
    return ((pos1[0] - pos2[0]) ** 2 + (pos1[1] - pos2[1]) ** 2) ** 0.5


def is_valid_position(x: int, y: int, width: int, height: int) -> bool:
    """
    Check if a position is within arena bounds.
    
    Args:
        x: X coordinate
        y: Y coordinate
        width: Arena width
        height: Arena height
    
    Returns:
        True if position is valid, False otherwise
    """
    return 0 <= x < width and 0 <= y < height


def get_adjacent_positions(
    x: int, y: int, width: int, height: int
) -> List[Tuple[int, int]]:
    """
    Get all valid adjacent positions.
    
    Args:
        x: Current X coordinate
        y: Current Y coordinate
        width: Arena width
        height: Arena height
    
    Returns:
        List of valid adjacent positions
    """
    adjacent = []
    for direction in Direction:
        dx, dy = DIRECTION_VECTORS[direction]
        new_x, new_y = x + dx, y + dy
        if is_valid_position(new_x, new_y, width, height):
            adjacent.append((new_x, new_y))
    return adjacent


def direction_to_target(
    from_pos: Tuple[int, int], to_pos: Tuple[int, int]
) -> Direction:
    """
    Get the direction to move from one position towards another.
    
    Args:
        from_pos: Starting position (x, y)
        to_pos: Target position (x, y)
    
    Returns:
        Direction to move towards target
    """
    dx = to_pos[0] - from_pos[0]
    dy = to_pos[1] - from_pos[1]
    
    # Prioritize horizontal movement if difference is larger
    if abs(dx) >= abs(dy):
        if dx > 0:
            return Direction.RIGHT
        elif dx < 0:
            return Direction.LEFT
        else:
            return Direction.UP  # Default if same position
    else:
        if dy > 0:
            return Direction.DOWN
        else:
            return Direction.UP


def clamp(value: int, min_val: int, max_val: int) -> int:
    """
    Clamp a value between min and max.
    
    Args:
        value: Value to clamp
        min_val: Minimum value
        max_val: Maximum value
    
    Returns:
        Clamped value
    """
    return max(min_val, min(value, max_val))
