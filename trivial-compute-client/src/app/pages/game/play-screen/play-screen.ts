import { Component, input } from '@angular/core';
import { Board } from '../board/board';
import { Player, Color, GridCoordinate } from '../common';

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
        let color: Color;
        switch (index) {
          case 0:
            color = Color.Red;
            break;
          case 1:
            color = Color.Yellow;
            break;
          case 2:
            color = Color.Green;
            break;
          default:
            color = Color.Blue
        }

        return {
          id: index,
          name: name,
          color: color,
          chips: new Set(),
          x: 4,
          y: 4,
        };
      });
    }
  });

  onBoardClick(event: GridCoordinate) {
    console.log(`Click event on square ${event.x}, ${event.y}`);
  }
}
