"""
board.py

Utility functions for board-specific logic such as square categorization,
movement, and special square identification.

This module includes logic for detecting special board positions such as
the headquarters square (typically the final square required for victory),
and the center square (used in final challenges and category selection).

Exports:
- is_headquarters_square: Function to determine if a given position is the HQ.
- is_center_square: Function to determine if a given position is the center square.
"""

from typing import Tuple

def is_headquarters_square(position: Tuple[int, int]) -> bool:
    """
    Check if a given board position corresponds to the headquarters square.

    The headquarters squares are the colored squares on each edge of the board
    where players collect chips.

    Args:
        position (Tuple[int, int]): The (x, y) board coordinates of the square.

    Returns:
        bool: True if the square is a headquarters square, False otherwise.
    """
    hq_positions = [(0, 4), (4, 0), (8, 4), (4, 8)]
    return position in hq_positions

def is_center_square(position: Tuple[int, int]) -> bool:
    """
    Check if a given board position corresponds to the center square.

    The center square is typically located at position (4, 4) and used for
    endgame conditions or special challenge rules.

    Args:
        position (Tuple[int, int]): The (x, y) board coordinates of the square.

    Returns:
        bool: True if the square is the center, False otherwise.
    """
    return position == (4, 4)
