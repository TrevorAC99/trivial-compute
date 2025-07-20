"""
board_service.py

This module provides logic to determine the question category
based on a player's current board position, using a layout
that matches the frontend boardColors definition.

Exports:
- determine_category(position): Async function that returns a category ID.
- CATEGORY_TILES: Dict[(x, y)] -> category ID.
- CATEGORY_POSITIONS: Dict[category ID] -> list of (x, y) positions.
"""

from typing import Tuple, Dict
from collections import defaultdict

# Category ID mapping
CATEGORY_IDS = {
    'R': 1,  # Red
    'B': 2,  # Blue
    'G': 3,  # Green
    'Y': 4,  # Yellow
}

# Board coordinates to exclude (HQs + dice corners)
EXCLUDED = {
    (0, 0), (0, 8), (8, 0), (8, 8),  # Dice
    (0, 4), (4, 0), (4, 8), (8, 4),  # HQs
}

# Frontend-derived color layout (9x9)
board_colors = [
    ['W', 'Y', 'B', 'G', 'R', 'Y', 'B', 'G', 'W'],
    ['R', '_', '_', '_', 'Y', '_', '_', '_', 'R'],
    ['G', '_', '_', '_', 'B', '_', '_', '_', 'Y'],
    ['B', '_', '_', '_', 'G', '_', '_', '_', 'B'],
    ['Y', 'B', 'G', 'R', 'W', 'B', 'Y', 'R', 'G'],
    ['R', '_', '_', '_', 'Y', '_', '_', '_', 'R'],
    ['G', '_', '_', '_', 'R', '_', '_', '_', 'Y'],
    ['B', '_', '_', '_', 'G', '_', '_', '_', 'B'],
    ['W', 'Y', 'R', 'G', 'B', 'Y', 'R', 'G', 'W'],
]

# Build CATEGORY_TILES: (x, y) -> category ID
CATEGORY_TILES: Dict[Tuple[int, int], int] = {}

for y, row in enumerate(board_colors):
    for x, color in enumerate(row):
        pos = (x, y)
        if pos in EXCLUDED or color not in CATEGORY_IDS:
            continue
        CATEGORY_TILES[pos] = CATEGORY_IDS[color]

# Fallback category ID (Red) if none is matched
DEFAULT_CATEGORY_ID = 1

# Build reverse lookup: category ID -> list of positions
CATEGORY_POSITIONS: Dict[int, list[Tuple[int, int]]] = defaultdict(list)
for pos, category_id in CATEGORY_TILES.items():
    CATEGORY_POSITIONS[category_id].append(pos)

# Async function to get category by position
async def determine_category(position: Tuple[int, int]) -> int:
    """
    Determine the category ID based on the player's board position.

    Args:
        position (Tuple[int, int]): The (x, y) coordinates on the board.

    Returns:
        int: The corresponding category ID from the CATEGORY_TILES map,
             or DEFAULT_CATEGORY_ID if the position is unmapped.
    """
    return CATEGORY_TILES.get(position, DEFAULT_CATEGORY_ID)
