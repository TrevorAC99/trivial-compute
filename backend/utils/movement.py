"""
movement.py

Provides movement-related utilities for the game board, including validation
of die-based movement and directional pathfinding.

Exports:
- get_valid_destinations: Returns all reachable coordinates from a position
  given a die roll, constrained to orthogonal directions and board boundaries.
"""

from typing import List, Tuple

# Dimensions of the game board
BOARD_WIDTH = 9
BOARD_HEIGHT = 9

def get_valid_destinations(x: int, y: int, die_roll: int) -> List[Tuple[int, int]]:
    """
    Calculate all valid board positions a player can move to
    from a given starting position using the die roll.

    Movement is allowed only in four orthogonal directions
    (up, down, left, right), and cannot go out of bounds.

    Args:
        x (int): Current X-coordinate of the player.
        y (int): Current Y-coordinate of the player.
        die_roll (int): Number rolled on the die (number of steps to take).

    Returns:
        List[Tuple[int, int]]: List of reachable board positions (x, y).
    """
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # Left, Right, Up, Down
    valid_moves = set()

    def dfs(pos: Tuple[int, int], steps_left: int):
        """
        Recursively explore all reachable positions from the current position
        using depth-first search.
        """
        if steps_left == 0:
            valid_moves.add(pos)
            return

        for dx, dy in directions:
            nx, ny = pos[0] + dx, pos[1] + dy
            if 0 <= nx < BOARD_WIDTH and 0 <= ny < BOARD_HEIGHT:
                dfs((nx, ny), steps_left - 1)

    # Start DFS from the current position
    dfs((x, y), die_roll)

    # Remove the original position; player must move
    valid_moves.discard((x, y))
    print(list(valid_moves))
    return list(valid_moves)
