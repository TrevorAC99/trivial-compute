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

  addPlayer() {
    const addingPlayer = this.formGroup.controls.playerName.value;

    if (addingPlayer)
      this.players.set([...this.players(), addingPlayer])

    this.formGroup.controls.playerName.setValue('');
  }
}
