export interface PlayerCreate {
  name: string;
  game_id: number;
  position_x?: number;
  position_y?: number;
}

export interface PlayerResponse {
  id: number;
  name: string;
  game_id: number;
  position_x: number;
  position_y: number;
  chips: number[];
  must_leave_headquarters: boolean;
  must_leave_center: boolean;
}


export interface ChipResponse {
  player_id: string;
  category_ids: number[];
}

export interface RankedPlayer extends PlayerResponse {
  rank: number;
  joinOrder: number;
}
