export interface GameCreate {
  category_ids: number[];
}

export interface GameResponse {
  id: number;
  current_turn: number;
  is_finished: boolean;
  category_ids: number[];
}

export interface TurnResponse {
  player: any;
  turn_index: number;
}

export interface MoveResponse {
  question: any;
  category_id: number;
  destination: [number, number];
  valid_moves: Record<string, [number, number][]>;
  victory: boolean;
}

export interface RollResponse {
  value: number;
  valid_moves: [number, number][];
}
