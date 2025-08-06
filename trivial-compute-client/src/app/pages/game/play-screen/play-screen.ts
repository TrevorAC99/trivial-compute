import { Component, input, output, signal, effect } from '@angular/core';
import { Board } from '../board/board';
import { Player, Color, GridCoordinate, BoardClickEvent } from '../common';
import { PlayerResponse } from '../../../core/models/player.model';
import { Question } from '../../../core/models/question.model';
import { Category } from '../../../core/models/category.model';
import { GameResponse, TurnResponse } from '../../../core/models/game.model';

type MediaType = 'image' | 'video' | 'audio' | 'unknown';

@Component({
  selector: 'app-play-screen',
  standalone: true,
  imports: [Board],
  templateUrl: './play-screen.html',
  styleUrl: './play-screen.scss'
})
export class PlayScreen {
  choiceOptions = signal<string[]>([]);
  isAnswerVisible = signal(false);
  answeringPlayerId = signal<number | null>(null);
  landedPlayerId = signal<number | null>(null);
  private lastQuestionId: number | null = null;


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

  categories = input<Category[]>([]);
  gameCategories = input<number[]>([]);

  currentQuestion = input<Question | null>();
  gameState = input<GameResponse | null>();
  currentTurn = input<TurnResponse>();
  lastRoll = input<number | null>(null);
  validMoves = input.required<GridCoordinate[], [number, number][]>({
    alias: 'validMoveOptions',
    transform: (moves: [number, number][]) =>
      moves ? moves.map(([x, y]) => ({ x, y } as GridCoordinate)) : []
  });

  onAnswer = output<{playerId: number, categoryId: number, correct: boolean}>();
  onMove = output<{playerId: number, destination: [number, number]}>();
  onRollDice = output<number>();

  onSelectFinalCategory = output<{categoryId: number}>();
  victoryAttempt: boolean = false;

  constructor() {
    effect(() => {
      this.victoryAttempt = false;

      const question = this.currentQuestion();
      if (question?.id !== this.lastQuestionId) {
        this.isAnswerVisible.set(false);
        this.lastQuestionId = question?.id ?? null;
        if (question) {
          // Set landed player as current turn player when question appears
          const currentPlayer = this.currentTurn()?.player;
          if (currentPlayer) {
            this.landedPlayerId.set(currentPlayer.id);
          }
          
          // Construct the list of question options for multiple choice
          if (question.type === 'multiple_choice') {
            const opts = [...(question.options ?? [])];
            opts.push(question.answer);
            this.shuffle(opts);
            this.choiceOptions.set(opts);
          } else {
            this.choiceOptions.set([]);
          }
        }
      }

      if (this.landedOnCenter(this.currentTurn()?.player.id) && this.playerHasAllHeadquarterChips() && !question) {
          this.victoryAttempt = true;
      }
    });
  }

  // Show the question options for multiple choice in a random order
  private shuffle(arr: string[]): void {
    for (let i = arr.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [arr[i], arr[j]] = [arr[j], arr[i]];
    }
  }

  getOptionLetter(index: number): string {
    return String.fromCharCode(65 + index);
  }

  onBoardClick(event: BoardClickEvent) {
    const currentPlayer = this.currentTurn()?.player;
    if (currentPlayer) {
      this.onMove.emit({
        playerId: currentPlayer.id,
        destination: [event.x, event.y]
      });
    }
  }

  onDiceClick(playerId: number) {
    const currentPlayer = this.currentTurn()?.player;
    if (currentPlayer && currentPlayer.id === playerId) {
      this.onRollDice.emit(playerId);
    }
  }

  showAnswer() {
    this.isAnswerVisible.set(true);
  }

  submitAnswer(correct: boolean) {
    const currentPlayer = this.currentTurn()?.player;

    // Prevent submission if not eligible;
    // with the way the valid moves and rolls work you'd never be able select the current space on you're next turn.
    // The game rules state that on their next turn, they roll the die and move again, but this was
    // preventing the player from answering the next question on a different tile.
    if (
      !currentPlayer ||
      this.currentQuestion() === null //||
      //currentPlayer.must_leave_headquarters ||
      //currentPlayer.must_leave_center
    ) {
      return;
    }

    this.onAnswer.emit({
    playerId: currentPlayer.id,
    categoryId: this.currentQuestion()!.category_id,
    correct: correct
    });
  }

  landedOnCenter(playerId: number): boolean {
    const player = this.players()?.find(p => p.id === playerId);
    if (!player) return false;
    return player.x === 4 && player.y === 4;
  }
  
  playerHasAllHeadquarterChips(): boolean {
    const playerChips = this.currentTurn()?.player.chips ?? [];

    if (this.gameCategories().every(id => playerChips.includes(id))) {
      if (!this.currentTurn()?.player.must_leave_center) {
        return true;
      } else if (this.currentTurn()?.player.must_leave_center) {
        return false; //TODO
      }
    }
    return false;
  }
  
  landedOnHeadquarter(playerId: number): boolean {
    const headquarters: [number, number][] = [
      [0, 4], [4, 0], [4, 8], [8, 4]
    ];

    const player = this.players()?.find(p => p.id === playerId);
    if (!player) return false;

    return headquarters.some(([x, y]) =>
      x === player.x && y === player.y
    );
  }
  
  playerHasHeadquarterChip(playerId: number, categoryId: number): boolean {
    const player = this.players()?.find(p => p.id === playerId);
    return !!player && player.chips.has(categoryId);
  }
  
  submitCenterCategory(categoryId: number) {
    this.onSelectFinalCategory.emit({categoryId: categoryId})
  }

  shouldGetChip(playerId: number): boolean {
    return this.landedPlayerId() === playerId;
  }

  getCategoryName(categoryId: number): string {
    const category = this.categories().find(c => c.id === categoryId);
    return category?.name || `Category ${categoryId}`;
  }

  getPlayerName(playerId: number): string {
    return this.players()?.find(p => p.id === playerId)?.name || 'Unknown Player';
  }

  getMediaType(url: string): MediaType {
    const extension = url.split('.').pop()?.toLowerCase();
    if (!extension) return 'unknown';

    if (['jpg', 'jpeg', 'png', 'gif', 'webp'].includes(extension)) {
      return 'image';
    }
    if (['mp4', 'webm', 'ogg'].includes(extension)) {
      return 'video';
    }
    if (['mp3', 'wav'].includes(extension)) {
      return 'audio';
    }
    return 'unknown';
  }
}

function assignColor(index: number): Color {
  switch (index) {
    case 0: return Color.Red;
    case 1: return Color.Yellow;
    case 2: return Color.Green;
    default: return Color.Blue;
  }
}
