import { PlayerResponse } from './player.model';

export interface BoardState {
  players: PlayerResponse[];
  current_turn_index: number;
  is_finished: boolean;
}


