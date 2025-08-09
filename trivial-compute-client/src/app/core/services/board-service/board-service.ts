import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { PlayerResponse } from '@core/models/player.model';


export interface BoardState {
  players: PlayerResponse[];
  current_turn_index: number;
  is_finished: boolean;
}

@Injectable({
  providedIn: 'root'
})
export class BoardService {

  private baseUrl = 'http://localhost:8000/board';

  constructor(private http: HttpClient) { }

  getPlayerPositions(gameId: number): Observable<PlayerResponse[]> {
    return this.http.get<PlayerResponse[]>(`${this.baseUrl}/positions/${gameId}`);
  }

  getBoardState(gameId: number): Observable<BoardState> {
    return this.http.get<BoardState>(`${this.baseUrl}/state/${gameId}`);
  }
}
