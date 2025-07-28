"""
movement.py

Provides movement-related utilities for the game board, including validation
of die-based movement and directional pathfinding.
"""

from typing import List, Tuple, Set

# Dimensions of the game board
BOARD_WIDTH = 9
BOARD_HEIGHT = 9

# Define the colored squares on the board (including HQ squares)
VALID_SQUARES: Set[Tuple[int, int]] = {
    (0,0),(1,0),(2,0),(3,0),(4,0),(5,0),(6,0),(7,0),(8,0),
    (0,1),                  (4,1),                  (8,1),
    (0,2),                  (4,2),                  (8,2),
    (0,3),                  (4,3),                  (8,3),
    (0,4),(1,4),(2,4),(3,4),(4,4),(5,4),(6,4),(7,4),(8,4),
    (0,5),                  (4,5),                  (8,5),
    (0,6),                  (4,6),                  (8,6),
    (0,7),                  (4,7),                  (8,7),
    (0,8),(1,8),(2,8),(3,8),(4,8),(5,8),(6,8),(7,8),(8,8),
}

def is_valid_square(x: int, y: int) -> bool:
    """Check if the coordinate represents a valid square on the board."""
    return (x, y) in VALID_SQUARES

def get_valid_destinations(x: int, y: int, die_roll: int) -> List[Tuple[int, int]]:
    """
    Calculate all valid board positions a player can move to
    from a given starting position using the die roll.

    Movement is allowed only in four orthogonal directions
    along the colored squares of the board.

    Args:
        x (int): Current X-coordinate of the player.
        y (int): Current Y-coordinate of the player.
        die_roll (int): Number rolled on the die (number of steps to take).

    Returns:
        List[Tuple[int, int]]: List of reachable board positions (x, y).
    """
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # Left, Right, Up, Down
    valid_moves = set()

    def dfs(pos: Tuple[int, int], steps_left: int, prevPos: Tuple[int, int]):
        """
        Recursively explore all reachable positions from the current position
        using depth-first search.
        """
        if steps_left == 0:
            if is_valid_square(*pos):
                valid_moves.add(pos)
            return

        for dx, dy in directions:
            nx, ny = pos[0] + dx, pos[1] + dy
            if nx == prevPos[0] and ny == prevPos[1]:
                continue
            # Only continue DFS if the next square is a valid colored square
            if 0 <= nx < BOARD_WIDTH and 0 <= ny < BOARD_HEIGHT and is_valid_square(nx, ny):
                dfs((nx, ny), steps_left - 1, pos)

    # Start DFS from the current position (must be a valid square)
    if is_valid_square(x, y):
        dfs((x, y), die_roll, (x, y))

    # Remove the original position; player must move
    valid_moves.discard((x, y))
    return list(valid_moves)
