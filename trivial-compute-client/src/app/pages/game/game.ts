// game.ts
import { Component, OnInit, OnDestroy, signal } from '@angular/core';
import { FormControl, FormGroup, ReactiveFormsModule, Validators } from '@angular/forms';
import { PlayScreen } from './play-screen/play-screen';
import { DatePipe } from '@angular/common';
import { PlayerService } from '../../core/services/player-service/player-service';
import { GameService } from '../../core/services/game-service/game-service';
import { BoardService } from '../../core/services/board-service/board-service';
import { GameRealTimeDataService} from '../../core/services/game-real-time-data-service/game-real-time-data-service';
import { PlayerCreate, PlayerResponse, RankedPlayer } from '../../core/models/player.model';
import { GameCreate, GameResponse, GameUpdate, GameStats, RollResponse, TurnResponse, MoveResponse } from '../../core/models/game.model';
import { Question } from '../../core/models/question.model';
import { takeUntil, takeWhile } from 'rxjs/operators';
import { interval, Subject } from 'rxjs';
import { GridCoordinate } from './common';



@Component({
  selector: 'app-game',
  imports: [PlayScreen, ReactiveFormsModule],
  providers: [DatePipe],
  standalone: true,
  templateUrl: './game.html',
  styleUrl: './game.scss'
})
export class Game implements OnInit, OnDestroy {
  private destroy$ = new Subject<void>();
  private joinCounter = 0;
  private startTime?: Date;
  private timerInterval?: any;
  private readonly maxGameUpdates = 50;

  gameCategories = [1, 2, 3, 4];

  // Game state signals
  players = signal<RankedPlayer[]>([]);
  gameState = signal<GameResponse | null>(null);
  currentTurn = signal<TurnResponse | undefined>(undefined);
  currentQuestion = signal<Question | null>(null);
  validMoves = signal<Record<string, [number, number][]>>({});
  currentValidMoves = signal<GridCoordinate[]>([]);

  // Real-time updates and stats
  gameUpdates = signal<GameUpdate[]>([]);
  gameStats = signal<GameStats>({
    totalMoves: 0,
    questionsAnswered: 0,
    correctAnswers: 0,
    currentRound: 1,
    timeElapsed: '00:00'
  });

  formGroup = new FormGroup({
    playerName: new FormControl('', [
      Validators.required,
      Validators.maxLength(20)
    ]),
  });

  playing = false;
  gameId?: number;
  lastRoll?: number;

  constructor(
    private playerService: PlayerService,
    private gameService: GameService,
    private realTimeService: GameRealTimeDataService,
    private boardService: BoardService,
    private datePipe: DatePipe,
  ) {}

  ngOnInit() {
    this.initializeGame();
  }

  ngOnDestroy() {
    this.cleanup();
  }

  getPlayerName(playerId: number): string {
    const player = this.players().find(p => p.id === playerId);
    return player?.name || 'Unknown';
  }

  hasChip(player: RankedPlayer, category: number): boolean {
    return player.chips?.includes(category) || false;
  }

  private cleanup() {
    if (this.gameId) {
      this.gameService.deleteGame(this.gameId).subscribe();
      this.gameService.deletePlayersInGame(this.gameId).subscribe();
    }
    if (this.timerInterval) {
      clearInterval(this.timerInterval);
    }
    this.realTimeService.disconnect();
    this.destroy$.next();
    this.destroy$.complete();
  }

  private initializeGame() {
    const defaultCategories: number[] = [1, 2, 3, 4];
    const gameCreate: GameCreate = { category_ids: defaultCategories };

    this.gameService.createGame(gameCreate)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (game) => {
          this.gameId = game.id;
          this.gameState.set(game);
          this.initializeRealTimeUpdates();
          this.playing = false;
          this.formGroup.reset();
          this.joinCounter = 0;
          this.loadPlayers();
          this.resetGameState();
        },
        error: (error) => console.error('Failed to create game:', error)
      });
  }

  private resetGameState() {
    this.currentTurn.set(undefined);
    this.currentQuestion.set(null);
    this.validMoves.set({});
    this.currentValidMoves.set([]);
    this.lastRoll = undefined;
    this.gameUpdates.set([]);
    this.gameStats.set({
      totalMoves: 0,
      questionsAnswered: 0,
      correctAnswers: 0,
      currentRound: 1,
      timeElapsed: '00:00'
    });
  }

  private initializeRealTimeUpdates() {
    if (!this.gameId) return;

    this.realTimeService.connect(this.gameId);
    this.realTimeService.messages$
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (event) => this.handleGameEvent(event),
        error: (error) => console.error('WebSocket error:', error)
      });
  }

  addPlayer() {
    if (!this.gameId || !this.formGroup.valid || this.players().length >= 4) return;

    const playerName = this.formGroup.controls.playerName.value;
    if (!playerName) return;

    const playerCreate: PlayerCreate = {
      name: playerName.trim(),
      game_id: this.gameId
    };

    this.playerService.joinGame(playerCreate)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: () => {
          this.loadPlayers();
          this.formGroup.reset();
        },
        error: (error) => console.error('Failed to add player:', error)
      });
  }

  confirmDeletePlayer(playerId: number) {
    const player = this.players().find(p => p.id === playerId);
    if (!player) return;

    if (confirm(`Are you sure you want to remove player "${player.name}"?`)) {
      this.removePlayer(playerId);
    }
  }

  removePlayer(playerId: number) {
    if (!this.gameId) return;

    this.playerService.deletePlayer(this.gameId, playerId)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: () => this.loadPlayers(),
        error: (error) => console.error('Failed to remove player:', error)
      });
  }

  private loadPlayers() {
    if (!this.gameId) return;

    this.playerService.getPlayersInGame(this.gameId)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (players) => {
          const rankedPlayers = players.map((player, index) => ({
            ...player,
            rank: index + 1,
            joinOrder: this.joinCounter++
          }));
          this.players.set(rankedPlayers);
        },
        error: (error) => console.error('Failed to load players:', error)
      });
  }

  movePlayerRank(playerId: number, direction: 'up' | 'down') {
    const currentPlayers = [...this.players()];
    const playerIndex = currentPlayers.findIndex(p => p.id === playerId);

    if (playerIndex === -1) return;

    if (direction === 'up' && playerIndex > 0) {
      [currentPlayers[playerIndex - 1], currentPlayers[playerIndex]] =
      [currentPlayers[playerIndex], currentPlayers[playerIndex - 1]];
    } else if (direction === 'down' && playerIndex < currentPlayers.length - 1) {
      [currentPlayers[playerIndex], currentPlayers[playerIndex + 1]] =
      [currentPlayers[playerIndex + 1], currentPlayers[playerIndex]];
    }

    currentPlayers.forEach((player, index) => {
      player.rank = index + 1;
    });

    this.players.set(currentPlayers);
  }

  startGame() {
    if (!this.gameId || this.players().length < 2) return;
    this.playing = true;
    this.getCurrentTurn();
    this.startTimer();
    this.startBoardStatePolling();
    this.updateBoardState(); // Initial state update
  }

  private startTimer() {
    this.startTime = new Date();
    this.timerInterval = setInterval(() => {
      if (!this.startTime) return;

      const now = new Date();
      const diff = now.getTime() - this.startTime.getTime();
      const minutes = Math.floor(diff / 60000);
      const seconds = Math.floor((diff % 60000) / 1000);

      const stats = this.gameStats();
      this.gameStats.set({
        ...stats,
        timeElapsed: `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`
      });
    }, 1000);
  }

  private getCurrentTurn() {
    if (!this.gameId) return;

    this.gameService.getCurrentTurn(this.gameId)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (turn) => this.currentTurn.set(turn),
        error: (error) => console.error('Failed to get current turn:', error)
      });
  }

  rollDice(playerId: number) {
    if (!this.gameId) return;

    this.gameService.rollDice(this.gameId, playerId)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response: RollResponse) => {
          this.lastRoll = response.value;
          this.validMoves.set({ [response.value]: response.valid_moves });
          this.currentValidMoves.set(
            response.valid_moves.map(([x, y]) => ({ x, y }))
          );
          this.addGameUpdate({
            type: 'roll',
            timestamp: new Date(),
            message: `Rolled a ${response.value}`,
            playerId
          });
        },
        error: (error) => console.error('Failed to roll dice:', error)
      });
  }

  makeMove(playerId: number, destination: [number, number]) {
    if (!this.gameId) return;

    this.gameService.movePlayer(this.gameId, playerId, destination)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response: MoveResponse) => {
          this.currentQuestion.set(response.question);
          this.validMoves.set({});
          this.currentValidMoves.set([]);
          this.lastRoll = undefined;
          this.loadPlayers();
          this.updateBoardState(); // Update positions after move
          this.addGameUpdate({
            type: 'move',
            timestamp: new Date(),
            message: `Moved to (${destination.join(', ')})`,
            playerId,
            details: { destination }
          });

          if (response.victory) {
            this.handleVictory(playerId);
          }
        },
        error: (error) => console.error('Failed to move player:', error)
      });
  }

  submitAnswer(playerId: number, categoryId: number, correct: boolean) {
    if (!this.gameId) return;

    this.gameService.submitAnswer(this.gameId, playerId, categoryId, correct)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response: TurnResponse) => {
          this.currentTurn.set(response);
          this.currentQuestion.set(null);

          const stats = this.gameStats();
          this.gameStats.set({
            ...stats,
            questionsAnswered: stats.questionsAnswered + 1,
            correctAnswers: stats.correctAnswers + (correct ? 1 : 0)
          });

          this.addGameUpdate({
            type: 'answer',
            timestamp: new Date(),
            message: `Answered ${correct ? 'correctly' : 'incorrectly'}`,
            playerId,
            details: { categoryId, correct }
          });

          if (response.turn_index === -1) {
            this.handleVictory(playerId);
          } else {
            this.loadPlayers();
          }
        },
        error: (error) => console.error('Failed to submit answer:', error)
      });
  }

  private handleVictory(playerId: number) {
    this.playing = false;
    if (this.gameId) {
      this.gameService.finishGame(this.gameId).subscribe();
    }

    this.addGameUpdate({
      type: 'victory',
      timestamp: new Date(),
      message: 'Won the game!',
      playerId
    });

    if (this.timerInterval) {
      clearInterval(this.timerInterval);
    }
    // Stop board state polling
    this.destroy$.next();
  }

  private addGameUpdate(update: GameUpdate) {
    const updates = this.gameUpdates();
    this.gameUpdates.set([update, ...updates.slice(0, this.maxGameUpdates - 1)]);
  }

  private handleGameEvent(event: any) {
    switch (event.event) {
      case 'player_moved':
        this.handleMoveEvent(event);
        break;
      case 'answer_result':
        this.handleAnswerEvent(event);
        break;
      case 'turn_advanced':
        this.getCurrentTurn();
        break;
      case 'game_finished':
        this.handleVictory(event.player_id);
        break;
    }
  }

  private handleMoveEvent(event: any) {
    if (event.question) {
      this.currentQuestion.set(event.question);
    }
    this.loadPlayers();
  }

  private handleAnswerEvent(event: any) {
    if (event.correct && event.earned_chip) {
      this.loadPlayers();
    }
    this.getCurrentTurn();
  }

  isPlayerTurn(playerId: number): boolean {
    return this.currentTurn()?.player?.id === playerId;
  }

  getValidMovesForRoll(): [number, number][] {
    if (!this.lastRoll) return [];
    return this.validMoves()[this.lastRoll.toString()] || [];
  }

  canMakeMove(playerId: number): boolean {
    return this.isPlayerTurn(playerId) && this.lastRoll !== undefined;
  }

  getPlayerStats(playerId: number) {
    const player = this.players().find(p => p.id === playerId);
    return {
      chips: player?.chips || [],
      position: player ? [player.position_x, player.position_y] : [0, 0],
      rank: player?.rank || 0
    };
  }

  private updateBoardState() {
  if (!this.gameId) return;

  this.boardService.getBoardState(this.gameId)
    .pipe(takeUntil(this.destroy$))
    .subscribe({
      next: (state) => {
        // Update players with positions
        const updatedPlayers = state.players.map(player => ({
          ...player,
          rank: this.players().find(p => p.id === player.id)?.rank || 1,
          joinOrder: this.players().find(p => p.id === player.id)?.joinOrder || 0
        }));
        this.players.set(updatedPlayers);

        // Update current turn
        this.currentTurn.set({
          player: state.players[state.current_turn_index],
          turn_index: state.current_turn_index
        });

        // Update game state
        if (this.gameState()) {
          this.gameState.set({
            ...this.gameState()!,
            is_finished: state.is_finished
          });
        }
      },
      error: (error) => console.error('Failed to update board state:', error)
    });
}

private startBoardStatePolling() {
  if (this.playing) {
    interval(2000)  // Poll every 2 seconds
      .pipe(
        takeUntil(this.destroy$),
        takeWhile(() => this.playing)
      )
      .subscribe(() => this.updateBoardState());
  }
}

  // Add this method to your component class
  formatTimestamp(date: Date): string {
    return date.toLocaleTimeString('en-US', {
      hour12: false,
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    });
  }
}
