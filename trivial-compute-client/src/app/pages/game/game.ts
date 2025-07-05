import { Component, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { PlayScreen } from './play-screen/play-screen';

@Component({
  selector: 'app-game',
  imports: [FormsModule, PlayScreen],
  templateUrl: './game.html',
  styleUrl: './game.scss'
})
export class Game {
  playersSignal = signal(['Anthony', 'Lemech', 'Steve', 'Trevor']);
  players: string[] = ['Anthony', 'Lemech', 'Steve', 'Trevor'];
  playerName: string = '';

  playing: boolean = true;
}
