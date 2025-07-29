import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { map, Observable } from 'rxjs';
import { GameResponse, RollResponse } from '../../models/game.model';
import { MoveResponse } from '../../models/game.model';
import { TurnResponse } from '../../models/game.model';
import { GameCreate } from '../../models/game.model';
import { HttpParams } from '@angular/common/http';


@Injectable({
  providedIn: 'root'
})
export class GameService {
  private apiUrl = 'http://localhost:8000/games';

  constructor(private http: HttpClient) { }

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
    const params = new HttpParams()
      .set('player_id', playerId);

    return this.http.post<MoveResponse>(
      `${this.apiUrl}/${gameId}/move`,
      { destination },
      { params }
    );
  }

  submitAnswer(gameId: number, playerId: number, categoryId: number, correct: boolean): Observable<TurnResponse> {
    const params = new HttpParams()
      .set('player_id', playerId.toString())
      .set('category_id', categoryId.toString())
      .set('correct', correct.toString());

    return this.http.post<TurnResponse>(`${this.apiUrl}/${gameId}/answer`,
      {},
      { params }
    );
  }

  rollDice(gameId: number, playerId: number): Observable<RollResponse> {
    return this.http.post<RollResponse>(`${this.apiUrl}/${gameId}/roll`, null, {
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
