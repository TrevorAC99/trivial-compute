import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { PlayerResponse } from '@core/models/player.model';
import { ChipResponse } from '@core/models/player.model';
import { PlayerCreate } from '@core/models/player.model';


@Injectable({
  providedIn: 'root'
})
export class PlayerService {
  private apiUrl = 'http://localhost:8000/players';

  constructor(private http: HttpClient) { }

  joinGame(payload: PlayerCreate): Observable<PlayerResponse> {
    return this.http.post<PlayerResponse>(`${this.apiUrl}/`, payload);
  }

  getPlayersInGame(gameId: number): Observable<PlayerResponse[]> {
    return this.http.get<PlayerResponse[]>(`${this.apiUrl}/game/${gameId}`);
  }

  getPlayerById(playerId: number, gameId: number): Observable<PlayerResponse> {
    const params = new HttpParams().set('game_id', gameId.toString());
    return this.http.get<PlayerResponse>(`${this.apiUrl}/${playerId}`, { params });
  }

  getPlayerChips(playerId: number, gameId: number): Observable<ChipResponse> {
    const params = new HttpParams().set('game_id', gameId.toString());
    return this.http.get<ChipResponse>(`${this.apiUrl}/${playerId}/chips`, { params });
  }

  deletePlayer(gameId: number, playerId: number): Observable<void> {
    const params = new HttpParams().set('game_id', gameId.toString());
    return this.http.delete<void>(`${this.apiUrl}/${playerId}`, { params });
  }
}
