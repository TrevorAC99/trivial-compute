import { Component, OnInit, OnDestroy, signal } from '@angular/core';
import { FormControl, FormGroup, ReactiveFormsModule, Validators } from '@angular/forms';
import { PlayScreen } from './play-screen/play-screen';
import { DatePipe, NgClass } from '@angular/common';
import { PlayerService } from '../../core/services/player-service/player-service';
import { GameService } from '../../core/services/game-service/game-service';
import { BoardService } from '../../core/services/board-service/board-service';
import { CategoryService } from '../../core/services/category-service/category-service';
import { QuestionService } from '../../core/services/question-service/question-service';
import { GameRealTimeDataService } from '../../core/services/game-real-time-data-service/game-real-time-data-service';
import { PlayerCreate, PlayerResponse, RankedPlayer } from '../../core/models/player.model';
import { GameCreate, GameResponse, GameUpdate, GameStats, RollResponse, TurnResponse, MoveResponse } from '../../core/models/game.model';
import { Question } from '../../core/models/question.model';
import { Category } from '../../core/models/category.model';
import { takeUntil, takeWhile } from 'rxjs/operators';
import { interval, Subject } from 'rxjs';
import { GridCoordinate } from './common';

@Component({
  selector: 'app-game',
  imports: [PlayScreen, ReactiveFormsModule, NgClass],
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
  private readonly updateInterval = 2000; // 2 seconds
  
  categories = signal<Category[]>([]);

  gameCategories = signal<number[]>([]);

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
    private categoryService: CategoryService,
    private questionService: QuestionService,
    private realTimeService: GameRealTimeDataService,
    private boardService: BoardService,
    private datePipe: DatePipe,
  ) {}

  ngOnInit() {
    this.loadCategories();
    // this.initializeGame();
  }

  ngOnDestroy() {
    this.cleanup();
  }

  // Mapping of hex color codes to numeric category IDs.
  // When get_random_question() is called, the question's category_id is remapped
  // based on the color code of its category. We initialize the game session using
  // the same ID mapping to ensure consistent lookup of category names and their
  // corresponding chips.
  private readonly CATEGORY_COLORS_TO_CODES: Record<string, number> = {
    '#ff0000': 0,  // Red
    '#00bfff': 1,  // Blue
    '#03f200': 2,  // Green
    '#fff600': 3   // Yellow
  };

  private loadCategories() {
    this.categoryService.getAll()
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (categories) => {
          // Remap category IDs based on their associated hex color values for use during session play.
          const updatedCategories = categories.map(category => ({
            ...category,
            id: this.CATEGORY_COLORS_TO_CODES[category.color.toLowerCase()]
          }));
          this.categories.set(updatedCategories);
          this.gameCategories.set(updatedCategories.map(c => c.id).sort((a, b) => a - b));

          // Initialize the game only after categories are loaded;
          // this ensures a proper session failure if category_ids.length !== 4
          this.initializeGame();
        },
        error: (error) => console.error('Failed to load categories:', error)
      });
  }

  // Public Methods
  getCategories(): Category[] {
    return this.categories().sort((a, b) => a.id! - b.id!);
  }

  getCategoryName(categoryId: number): string {
    const category = this.categories().find(c => c.id === categoryId);
    return category?.name || `Category ${categoryId}`;
  }

  getPlayerName(playerId: number): string {
    const player = this.players().find(p => p.id === playerId);
    return player?.name || 'Unknown';
  }

  hasChip(player: RankedPlayer, category: number): boolean {
    return player.chips?.includes(category) || false;
  }

  isPlayerTurn(playerId: number): boolean {
    return this.currentTurn()?.player?.id === playerId;
  }

  canMakeMove(playerId: number): boolean {
    return this.isPlayerTurn(playerId) && this.lastRoll !== undefined;
  }

  getValidMovesForRoll(): [number, number][] {
    if (!this.lastRoll) return [];
    return this.validMoves()[this.lastRoll.toString()] || [];
  }

  getPlayerStats(playerId: number) {
    const player = this.players().find(p => p.id === playerId);
    return {
      chips: player?.chips || [],
      position: player ? [player.position_x, player.position_y] : [0, 0],
      rank: player?.rank || 0
    };
  }

  formatTimestamp(date: Date): string {
    return date.toLocaleTimeString('en-US', {
      hour12: false,
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    });
  }

  getPlayerChipsDisplay(chips: number[]): string {
    return chips ? chips.map(c => this.getCategoryName(c)).join(', ') : '';
  }

    // Game Actions
  startGame() {
    if (!this.gameId || this.players().length < 2) return;

    this.playing = true;
    this.getCurrentTurn();
    this.startTimer();
    this.startBoardStatePolling();
    this.updateBoardState();
  }

  addPlayer() {
    if (this.gameCategories().length !== 4) {
      alert('You must have exactly 4 categories with questions to start the game.');
      return;
    }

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

  movePlayerRank(playerId: number, direction: 'up' | 'down') {
    const currentPlayers = [...this.players()];
    const playerIndex = currentPlayers.findIndex(p => p.id === playerId);

    if (playerIndex === -1) return;

    const newIndex = direction === 'up' ? playerIndex - 1 : playerIndex + 1;
    if (newIndex < 0 || newIndex >= currentPlayers.length) return;

    [currentPlayers[playerIndex], currentPlayers[newIndex]] =
    [currentPlayers[newIndex], currentPlayers[playerIndex]];

    currentPlayers.forEach((player, index) => {
      player.rank = index + 1;
    });

    this.players.set(currentPlayers);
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
            message: `${this.getPlayerName(playerId)} rolled a ${response.value}`,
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
          // Reset move-related state
          this.validMoves.set({});
          this.currentValidMoves.set([]);
          this.lastRoll = undefined;

          // Set new question if exists
          this.currentQuestion.set(response.question);

          // Update game state
          this.loadPlayers();
          this.updateBoardState();

          // Update statistics
          const stats = this.gameStats();
          this.gameStats.set({
            ...stats,
            totalMoves: stats.totalMoves + 1
          });


          let message = `${this.getPlayerName(playerId)} moved to (${destination.join(', ')})`;

          if (this.landedOnRollAgain(destination)) {
            message += ` Roll again!`
          }

          // Add move to game updates
          this.addGameUpdate({
            type: 'move',
            timestamp: new Date(),
            message: message,
            playerId,
            details: { destination }
          });

          // Check for victory
          if (response.victory) {
            this.handleVictory(playerId);
          }
        },
        error: (error) => console.error('Failed to move player:', error)
      });
  }

  landedOnRollAgain(destination: [number, number]): boolean {
    const roll_again: [number, number][] = [
      [0, 0], [0, 8], [8, 8], [8, 0]
    ];

    return roll_again.some(([x, y]) =>
      x === destination[0] && y === destination[1]
    );
  }

  landedOnHeadquarter(playerId: number): boolean {
    const headquarters: [number, number][] = [
      [0, 4], [4, 0], [4, 8], [8, 4]
    ];

    const player = this.players()?.find(p => p.id === playerId);
    if (!player) return false;

    return headquarters.some(([x, y]) =>
      x === player.position_x && y === player.position_y
    );
  }

  playerHasHeadquarterChip(playerId: number, categoryId: number): boolean {
    const player = this.players()?.find(p => p.id === playerId);
    return !!player && player.chips.includes(categoryId);
  }

  landedOnCenter(playerId: number): boolean {
    const player = this.players()?.find(p => p.id === playerId);
    if (!player) return false;
    return player.position_x === 4 && player.position_y === 4;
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

  submitFinalCategory(categoryId: number) {
    // get a random question from the selected category name.
    this.questionService.getRandomById(categoryId).subscribe({
        next: (response) => {
          this.currentQuestion.set(response);
        }
      });
  }

  submitAnswer(playerId: number, categoryId: number, correct: boolean) {
    if (!this.gameId) return;

    this.currentQuestion.set(null);

    this.gameService.submitAnswer(this.gameId, playerId, categoryId, correct)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response: TurnResponse) => {
          const stats = this.gameStats();
          this.gameStats.set({
            ...stats,
            questionsAnswered: stats.questionsAnswered + 1,
            correctAnswers: stats.correctAnswers + (correct ? 1 : 0)
          });

          const player = this.players().find(p => p.id === playerId);
          const chips = player?.chips?.length ?? 0;
          // Add a little more info to the game updates in the case of earning a chip.
          let message = `${this.getPlayerName(playerId)} answered ${correct ? 'correctly' : 'incorrectly'} in ${this.getCategoryName(categoryId)}`;

          if (this.landedOnHeadquarter(playerId) && !this.playerHasHeadquarterChip(playerId, categoryId) && correct) {
            // if they have 3 chips already and obtaining the 4th, conmmunicate that they can go to the center now.
            if (chips === 3) {
              message += ` and successfully earned a chip! Make your way back to the center for an attempt at victory!`
            } else { // since the chips have not been updated yet we'd need to account for them being about to obtain another.
              message += ` and successfully earned a chip! ${Math.max(0, this.gameCategories().length - (chips + 1))} more to go!`;
            }
          } else if (this.landedOnHeadquarter(playerId) && !this.playerHasHeadquarterChip(playerId, categoryId) && !correct) {
              message += `. You must leave the headquarters square before another attempt.`;
          }
          
          if (this.landedOnCenter(playerId) && this.playerHasAllHeadquarterChips() && !correct) {
              message += `. You must leave the center square before another attempt.`;
          } else if (this.landedOnCenter(playerId) && this.playerHasAllHeadquarterChips() && correct) {
            message += ` at the center square!`
          }

          this.addGameUpdate({
            type: 'answer',
            timestamp: new Date(),
            message: message,
            playerId,
            details: { categoryId, correct }
          });

          if (response.turn_index === -1) {
            this.handleVictory(playerId);
            return;
          }

          this.loadPlayers();
          this.currentTurn.set(response);
          this.updateBoardState();
        },
        error: (error) => {
          console.error('Failed to submit answer:', error);
          this.currentQuestion.set(null);
        }
      });
  }

  // Private Methods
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
    const gameCreate: GameCreate = { category_ids: this.gameCategories() };

    this.gameService.createGame(gameCreate)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (game) => {
          this.gameId = game.id;
          this.gameState.set(game);
          this.initializeRealTimeUpdates();
          this.resetGameState();
          this.loadPlayers();
          this.playing = false;
          this.formGroup.reset();
          this.joinCounter = 0;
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

  private handleGameEvent(event: any) {
    switch (event.event) {
      case 'player_moved':
        if (event.question) {
          this.currentQuestion.set(event.question);
        }
        this.loadPlayers();
        this.updateBoardState();
        break;

      case 'answer_result':
        const shouldUpdateState = event.earned_chip || !event.correct;
        if (shouldUpdateState) {
          this.loadPlayers();
          this.updateBoardState();
        }
        break;

      case 'turn_advanced':
        this.getCurrentTurn();
        this.updateBoardState();
        break;

      case 'game_finished':
        this.handleVictory(event.player_id);
        break;
    }
  }

  private removePlayer(playerId: number) {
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

  private handleVictory(playerId: number) {
    this.playing = false;

    if (this.gameId) {
      this.gameService.finishGame(this.gameId).subscribe();
    }

    this.addGameUpdate({
      type: 'victory',
      timestamp: new Date(),
      message: `${this.getPlayerName(playerId)} won the game!`,
      playerId
    });

    if (this.timerInterval) {
      clearInterval(this.timerInterval);
    }

    this.destroy$.next();
    setTimeout(() => {
      window.location.reload();
    }, 5000);
  }

  private addGameUpdate(update: GameUpdate) {
    const updates = this.gameUpdates();
    this.gameUpdates.set([update, ...updates.slice(0, this.maxGameUpdates - 1)]);
  }

  private updateBoardState() {
    if (!this.gameId) return;

    this.boardService.getBoardState(this.gameId)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (state) => {
          // Update players with preserved ranks
          const updatedPlayers = state.players.map(player => ({
            ...player,
            rank: this.players().find(p => p.id === player.id)?.rank || 1,
            joinOrder: this.players().find(p => p.id === player.id)?.joinOrder || 0
          }));
          this.players.set(updatedPlayers);

          // Update turn state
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
      interval(this.updateInterval)
        .pipe(
          takeUntil(this.destroy$),
          takeWhile(() => this.playing)
        )
        .subscribe(() => this.updateBoardState());
    }
  }
}
