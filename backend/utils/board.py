"""
board.py

Utility functions for board-specific logic such as square categorization,
movement, and special square identification.

This module includes logic for detecting special board positions such as
the headquarters square (typically the final square required for victory).

Exports:
- is_headquarters_square: Function to determine if a given position is the HQ.
"""

from typing import Tuple

def is_headquarters_square(position: Tuple[int, int]) -> bool:
    """
    Check if a given board position corresponds to the headquarters square.

    The headquarters square is the central location a player must reach
    (with all required chips) to win the game.

    Args:
        position (Tuple[int, int]): The (x, y) board coordinates of the square.

    Returns:
        bool: True if the square is the HQ, False otherwise.
    """
    hq_positions = [(0, 4), (4, 0), (8, 4), (4, 8)]

    return position in hq_positions
