"""
session.py

Utility functions for interacting with and modifying session data
stored in Redis. These functions help manage player state inside
the session dictionary, including position updates and win condition checks.

Exports:
- find_session_player: Locate a specific player in the session by ID.
- has_all_required_chips: Check if a player has collected all required chips.
- update_session_player_position: Modify a player's position inside the session.
"""

from typing import Dict, Any, Optional, List

def find_session_player(session: Dict[str, Any], player_id: int) -> Optional[Dict[str, Any]]:
    """
    Retrieve a player's session data from the session object.

    Args:
        session (dict): The session dictionary containing game state.
        player_id (int): The ID of the player to find.

    Returns:
        dict | None: The player dictionary if found, else None.
    """
    for player in session.get("players", []):
        if player["id"] == player_id:
            return player
    return None


def has_all_required_chips(player_chips: List[int], required_chips: List[int]) -> bool:
    """
    Determine if a player has collected all required category chips.

    Args:
        player_chips (List[int]): The category IDs the player has collected.
        required_chips (List[int]): The category IDs needed to win.

    Returns:
        bool: True if all required chips are collected, False otherwise.
    """
    return sorted(player_chips) == sorted(required_chips)


def update_session_player_position(session: Dict[str, Any], player_id: int, x: int, y: int) -> None:
    """
    Update a player's position inside the Redis session.

    Args:
        session (dict): The session state dictionary.
        player_id (int): The player to update.
        x (int): New X-coordinate.
        y (int): New Y-coordinate.
    """
    for player in session.get("players", []):
        if player["id"] == player_id:
            player["position_x"] = x
            player["position_y"] = y
            break
