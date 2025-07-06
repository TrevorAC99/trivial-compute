import { Component, signal } from '@angular/core';
import { FormControl, FormGroup, ReactiveFormsModule, Validators } from '@angular/forms';
import { PlayScreen } from './play-screen/play-screen';

@Component({
  selector: 'app-game',
  imports: [PlayScreen, ReactiveFormsModule],
  templateUrl: './game.html',
  styleUrl: './game.scss'
})
export class Game {
  players = signal(['Anthony', 'Lemech', 'Steve', 'Trevor']);
  formGroup = new FormGroup({
    playerName: new FormControl('', Validators.required),
  });

  playing: boolean = false;
  
  removePlayer(removeAt: number) {
    this.players.update((players) => players.filter((_, index) => index !== removeAt));
  }

  playerUp(index: number) {
    const players = [...this.players()];
    const temp = players[index];
    players[index] = players[index - 1];
    players[index - 1] = temp;
    this.players.set(players);
  }

  playerDown(index: number) {
    const players = [...this.players()];
    const temp = players[index];
    players[index] = players[index + 1];
    players[index + 1] = temp;
    this.players.set(players);
  }

  addPlayer() {
    const addingPlayer = this.formGroup.controls.playerName.value;

    if (addingPlayer)
      this.players.set([...this.players(), addingPlayer])

    this.formGroup.controls.playerName.setValue('');
  }
}
