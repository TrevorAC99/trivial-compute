import { Component, input, signal } from '@angular/core';
import { Board } from '../board/board';
import { Player, Color, GridCoordinate, BoardClickEvent } from '../common';

@Component({
  selector: 'app-play-screen',
  imports: [Board],
  templateUrl: './play-screen.html',
  styleUrl: './play-screen.scss'
})
export class PlayScreen {
  players = input.required<Player[], string[]>({
    transform: (playerNames) => {
      return playerNames.map((name, index) => {
        return {
          id: index,
          name: name,
          color: assignColor(index),
          chips: new Set(),
          x: 4,
          y: 4,
        };
      });
    }
  });

  currentPlayerId = signal<number>(0); // Currently dummy value
  validMoveOptions = signal<GridCoordinate[]>([{x: 0, y: 1}]);

  onBoardClick(event: BoardClickEvent) {
    console.log(`Click event on square ${event.x}, ${event.y}, ${event.horizontal}, ${event.vertical}`);
  }

  nextPlayer() {
    this.currentPlayerId.update((current) => (current + 1) % this.players().length)
  }

  d6() {
    return Math.floor(Math.random() * 6) + 1;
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
