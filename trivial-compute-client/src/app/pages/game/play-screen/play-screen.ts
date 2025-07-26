
import { Component, input, output, EventEmitter } from '@angular/core';
import { Board } from '../board/board';
import { Player, Color, GridCoordinate, BoardClickEvent } from '../common';
import { PlayerResponse } from '../../../core/models/player.model';
import { GameResponse, TurnResponse } from '../../../core/models/game.model';

@Component({
  selector: 'app-play-screen',
  standalone: true,
  imports: [Board],
  templateUrl: './play-screen.html'
})
export class PlayScreen {
  players = input.required<Player[], PlayerResponse[]>({
    transform: (responses: PlayerResponse[]) =>
      responses.map((player, index) => ({
        id: player.id,
        name: player.name,
        color: assignColor(index),
        chips: new Set(player.chips),
        x: player.position_x,
        y: player.position_y,
      }))
  });

  gameState = input<GameResponse | null>();
  currentTurn = input<TurnResponse>();
  validMoves = input.required<GridCoordinate[], [number, number][]>({
    alias: 'validMoveOptions',
    transform: (moves: [number, number][]) =>
      moves ? moves.map(([x, y]) => ({ x, y } as GridCoordinate)) : []
  });

  onMove = output<{playerId: number, destination: [number, number]}>();

  onBoardClick(event: BoardClickEvent) {
    const currentPlayer = this.currentTurn()?.player;
    if (currentPlayer) {
      this.onMove.emit({
        playerId: currentPlayer.id,
        destination: [event.x, event.y]
      });
    }
  }
}

function assignColor(index: number): Color {
  switch (index) {
    case 0:
      return Color.Red;
    case 1:
      return Color.Yellow;
    case 2:
      return Color.Green;
    default:
      return Color.Blue;
  }
}
