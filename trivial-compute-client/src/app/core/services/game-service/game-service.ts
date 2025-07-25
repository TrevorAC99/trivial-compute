import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import {GameResponse, RollResponse} from '../../models/game.model';
import { MoveResponse } from '../../models/game.model';
import { TurnResponse } from '../../models/game.model';
import { GameCreate } from '../../models/game.model';


@Injectable({
  providedIn: 'root'
})
export class GameService {
  private apiUrl = 'http://localhost:8000/games';
  private apiRoot = 'http://localhost:8000/gameplay';

  constructor(private http: HttpClient) {}

  createGame(data: GameCreate): Observable<GameResponse> {
    return this.http.post<GameResponse>(`${this.apiUrl}/`, data);
  }

  getGame(gameId: number): Observable<GameResponse> {
    return this.http.get<GameResponse>(`${this.apiUrl}/${gameId}`);
  }

  getCurrentTurn(gameId: number): Observable<TurnResponse> {
    return this.http.get<TurnResponse>(`${this.apiUrl}/${gameId}/current-turn`);
  }

  movePlayer(gameId: number, playerId: number, destination: [number, number]): Observable<MoveResponse> {
    return this.http.post<MoveResponse>(`${this.apiUrl}/${gameId}/move`, {
      player_id: playerId,
      destination
    });
  }

  submitAnswer(gameId: number, playerId: number, categoryId: number, correct: boolean): Observable<TurnResponse> {
    return this.http.post<TurnResponse>(`${this.apiRoot}/${gameId}/answer`, {
      player_id: playerId,
      category_id: categoryId,
      correct
    });
  }

  rollDice(gameId: number, playerId: number): Observable<RollResponse> {
    return this.http.post<RollResponse>(`${this.apiRoot}/${gameId}/roll`, null, {
      params: { player_id: playerId.toString() }
    });
  }

  deleteGame(gameId: number): Observable<void> {
    return this.http.delete<void>(`${this.apiUrl}/${gameId}`);
  }


  deletePlayersInGame(gameId: number): Observable<void> {
    return this.http.delete<void>(`${this.apiUrl}/${gameId}/players`);
  }

  finishGame(gameId: number): Observable<any> {
    return this.http.put(`${this.apiUrl}/${gameId}/finish`, {});
  }

  getValidMoves(gameId: number, playerId: number): Observable<{ [roll: string]: [number, number][] }> {
    return this.http.get<{ [roll: string]: [number, number][] }>(
      `${this.apiUrl}/${gameId}/valid_moves`,
      { params: { player_id: playerId.toString() } }
    );
  }
}
