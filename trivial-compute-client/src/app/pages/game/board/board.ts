import { Component, ElementRef, input, OnDestroy, OnInit, output, viewChild } from '@angular/core';
import { Category, Color, Player, GridCoordinate, BoardClickEvent } from '../common';

interface BoardSize {
  squareSize: number;
  halfSquareSize: number;
  quarterSquareSize: number;
  lineWidth: number;
  fontSize: number;
}

@Component({
  selector: 'app-board',
  standalone: true,
  imports: [],
  templateUrl: './board.html',
  styleUrl: './board.scss'
})
export class Board implements OnInit, OnDestroy {
  frameRequestHandle?: number;
  boardSize!: BoardSize;

  gameBoardRef = viewChild.required<ElementRef<HTMLCanvasElement>>('gameBoard');
  gameBoard!: HTMLCanvasElement;
  ctx!: CanvasRenderingContext2D;

  players = input.required<Player[]>();
  currentPlayerId = input<number | null>();
  validMoveOptions = input<GridCoordinate[]>([]);
  diceRoll = input<number | null>();

  boardClick = output<BoardClickEvent>();
  diceClick = output<number>();

  ngOnInit() {
    this.gameBoard = this.gameBoardRef().nativeElement;
    this.ctx = this.gameBoard.getContext('2d')!;
    this.setBoardSize(160);
    this.start();
  }

  ngOnDestroy() {
    this.stop();
  }

  onBoardClick(event: MouseEvent) {
    const { squareSize } = this.boardSize;
    const x = Math.floor(event.offsetX * 2 / squareSize);
    const y = Math.floor(event.offsetY * 2 / squareSize);

    if (this.validMoveOptions().filter((coord) => (coord.x === x && coord.y === y)).length === 0) {
      // Check for dice click first
      if ((x === 0 || x === 8) && (y === 0 || y === 8)) {
        if (this.currentPlayerId()) {
          this.diceClick.emit(this.currentPlayerId()!);
        }
        return;
      }
    }

    const horizontal = (event.offsetX * 2) < ((x + 0.5) * squareSize) ? 'left' : 'right';
    const vertical = (event.offsetY * 2) < ((y + 0.5) * squareSize) ? 'top' : 'bottom';
    this.boardClick.emit({ x, y, horizontal, vertical });
  }

  increaseBoardSize() {
    this.setBoardSize(this.boardSize.squareSize + 8);
  }

  decreaseBoardSize() {
    if (this.boardSize.squareSize > 40) {
      this.setBoardSize(this.boardSize.squareSize - 8);
    }
  }

  private start() {
    const step = (time: DOMHighResTimeStamp) => {
      this.draw(time);
      this.frameRequestHandle = requestAnimationFrame(step);
    }
    step(Number(document.timeline.currentTime));
  }

  private stop() {
    if (this.frameRequestHandle) {
      cancelAnimationFrame(this.frameRequestHandle);
    }
  }

  private setBoardSize(squareSize: number) {
    this.boardSize = {
      squareSize,
      halfSquareSize: squareSize / 2,
      quarterSquareSize: squareSize / 4,
      lineWidth: squareSize / 20,
      fontSize: squareSize * 0.35
    };
    d6Cache.clear();
    this.gameBoard.style.height = `${squareSize * 9 / 2}px`;
    this.gameBoard.style.width = `${squareSize * 9 / 2}px`;
    this.gameBoard.height = this.boardSize.squareSize * 9;
    this.gameBoard.width = this.boardSize.squareSize * 9;
  }

  private draw(time: number) {
    const { ctx, boardSize } = this;
    const { squareSize, lineWidth, fontSize } = boardSize;

    ctx.clearRect(0, 0, this.gameBoard.width, this.gameBoard.height);

    // Draw board squares
    for (let x = 0; x < 9; x++) {
      for (let y = 0; y < 9; y++) {
        const square = boardColors[y][x];
        if (square === Square._) continue;
        ctx.fillStyle = square;
        ctx.fillRect(squareSize * x, squareSize * y, squareSize, squareSize);
        ctx.strokeRect(squareSize * x, squareSize * y, squareSize, squareSize);
      }
    }

    // Board outline
    ctx.lineWidth = lineWidth * 2;
    ctx.strokeRect(0, 0, squareSize * 9, squareSize * 9);

    // HQ text
    ctx.lineWidth = lineWidth;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = 'black';
    ctx.font = `${fontSize}px sans-serif`;

    ['HQ'].forEach((text, i) => {
      const positions = [[4.5, 0.5], [0.5, 4.5], [8.5, 4.5], [4.5, 8.5]];
      positions.forEach(([x, y]) => {
        ctx.fillText(text, squareSize * x, squareSize * y);
      });
    });

    // Draw dice
    [[0, 0], [8, 0], [0, 8], [8, 8]].forEach(([x, y]) => {
      this.drawCornerD6(x, y);
    });

    // Draw players
    this.drawPlayers(time);

    // Draw valid moves
    this.drawValidMoves(time);
  }

  private drawPlayers(time: number) {
    // Draw non-current players first
    this.players().forEach((player, index) => {
      if (this.currentPlayerId() === player.id) return;
      this.drawPlayer(player, index % 2, Math.floor(index / 2), time);
    });

    // Draw current player on top
    this.players().forEach((player, index) => {
      if (this.currentPlayerId() !== player.id) return;
      this.drawPlayer(player, index % 2, Math.floor(index / 2), time);
    });
  }

  private drawValidMoves(time: number) {
    const { ctx, boardSize: { squareSize, lineWidth } } = this;

    this.validMoveOptions().forEach(({ x, y }) => {
      const circle = new Path2D();
      const circleRadius = squareSize * 0.25 + squareSize * 0.25 * (Math.sin(time / 300) / 3 + 0.5);
      circle.arc((x + 0.5) * squareSize, (y + 0.5) * squareSize, circleRadius, 0, Math.PI * 2);

      const dot = new Path2D();
      const dotRadius = circleRadius / 2;
      dot.arc((x + 0.5) * squareSize, (y + 0.5) * squareSize, dotRadius, 0, Math.PI * 2);

      ctx.lineWidth = lineWidth * 0.75;
      ctx.strokeStyle = 'black';
      ctx.stroke(circle);
      ctx.fillStyle = 'black';
      ctx.fill(dot);
    });
  }

  private drawPlayer(player: Player, relX: number, relY: number, time: number) {
    const { ctx, boardSize: { squareSize, quarterSquareSize, lineWidth, fontSize } } = this;

    // Player pawn
    const circle = new Path2D();
    const radius = this.currentPlayerId() === player.id
      ? quarterSquareSize * 0.75 + (Math.sin(time / 300) / 2 + 0.5) * quarterSquareSize * 0.4
      : quarterSquareSize;

    circle.arc(
      (0.25 + (relX * 0.5) + player.x) * squareSize,
      (0.25 + (relY * 0.5) + player.y) * squareSize,
      radius,
      0,
      Math.PI * 2
    );

    ctx.fillStyle = player.color;
    ctx.fill(circle);
    ctx.lineWidth = lineWidth * 0.5;
    ctx.stroke(circle);

    // Player name
    ctx.fillStyle = 'black';
    ctx.font = `${fontSize}px sans-serif`;
    const name = this.currentPlayerId() === player.id ? `★ ${player.name} ★` : player.name;
    ctx.fillText(name, squareSize * (2.5 + relX * 4), squareSize * (1.5 + relY * 4));

    // Chips
    this.drawChipSquare(player, relX, relY);
  }

  private drawCornerD6(boardX: number, boardY: number) {
    const key = boardX + boardY * 9;
    //console.log(key);
    //console.log(boardX, boardY);
    let fn = d6Cache.get(key);
    if (!fn || this.diceRoll()) {
      fn = this.getD6Fn(boardX, boardY, this.diceRoll() || 6);
      d6Cache.set(key, fn);
    }
    fn(this.ctx);
  }

  private getD6Fn(boardX: number, boardY: number, value: number) {
    const { boardSize: { squareSize, halfSquareSize, lineWidth } } = this;
    const rectX = (0.25 + boardX) * squareSize;
    const rectY = (0.25 + boardY) * squareSize;
    const centerX = (0.5 + boardX) * squareSize;
    const centerY = (0.5 + boardY) * squareSize;
    const dotOffset = squareSize / 7;

    const dotPositions: [number, number][] = [];

    if (value % 2 === 1) {
      dotPositions.push([centerX, centerY]);
    }
    if (value >= 2) {
      dotPositions.push(
        [centerX - dotOffset, centerY - dotOffset],
        [centerX + dotOffset, centerY + dotOffset]
      );
    }
    if (value >= 4) {
      dotPositions.push(
        [centerX + dotOffset, centerY - dotOffset],
        [centerX - dotOffset, centerY + dotOffset]
      );
    }
    if (value === 6) {
      dotPositions.push(
        [centerX - dotOffset, centerY],
        [centerX + dotOffset, centerY]
      );
    }

    const dots = dotPositions.map(([x, y]) => {
      const dot = new Path2D();
      dot.arc(x, y, squareSize / 18, 0, Math.PI * 2);
      return dot;
    });

    return (ctx: CanvasRenderingContext2D) => {
      ctx.lineWidth = lineWidth * 0.75;
      ctx.strokeStyle = 'black';
      ctx.strokeRect(rectX, rectY, halfSquareSize, halfSquareSize);
      ctx.fillStyle = 'black';
      dots.forEach(dot => ctx.fill(dot));
    };
  }

  private drawChipSquare(player: Player, relX: number, relY: number) {
    const { ctx, boardSize: { squareSize, halfSquareSize, lineWidth } } = this;
    const chipSquareX = squareSize * (2 + relX * 4);
    const chipSquareY = squareSize * (2 + relY * 4);

    ctx.lineWidth = lineWidth;
    ctx.fillStyle = player.color;
    ctx.fillRect(
      chipSquareX - squareSize * 0.25,
      chipSquareY - squareSize * 0.25,
      squareSize * 1.5,
      squareSize * 1.5
    );
    ctx.strokeRect(
      chipSquareX - squareSize * 0.25,
      chipSquareY - squareSize * 0.25,
      squareSize * 1.5,
      squareSize * 1.5
    );

    const drawSingleChip = (category: Category, color: Color, relX: number, relY: number) => {
      ctx.fillStyle = player.chips.has(category) ? color : 'white';
      ctx.fillRect(
        chipSquareX + halfSquareSize * relX,
        chipSquareY + halfSquareSize * relY,
        halfSquareSize,
        halfSquareSize
      );
      ctx.strokeRect(
        chipSquareX + halfSquareSize * relX,
        chipSquareY + halfSquareSize * relY,
        halfSquareSize,
        halfSquareSize
      );
    };

    drawSingleChip(Category.Red, Color.Red, 0, 0);
    drawSingleChip(Category.Blue, Color.Blue, 1, 0);
    drawSingleChip(Category.Green, Color.Green, 0, 1);
    drawSingleChip(Category.Yellow, Color.Yellow, 1, 1);
  }
}

const d6Cache = new Map<number, (ctx: CanvasRenderingContext2D) => void>();

const enum Square {
  _,
  W = 'white',
  R = Color.Red,
  B = Color.Blue,
  G = Color.Green,
  Y = Color.Yellow,
}

type BoardRow = [Square, Square, Square, Square, Square, Square, Square, Square, Square];
type BoardLayout = [BoardRow, BoardRow, BoardRow, BoardRow, BoardRow, BoardRow, BoardRow, BoardRow, BoardRow];

const boardColors: BoardLayout = [
  [Square.W, Square.Y, Square.B, Square.G, Square.R, Square.Y, Square.B, Square.G, Square.W],
  [Square.R, Square._, Square._, Square._, Square.Y, Square._, Square._, Square._, Square.R],
  [Square.G, Square._, Square._, Square._, Square.B, Square._, Square._, Square._, Square.Y],
  [Square.B, Square._, Square._, Square._, Square.G, Square._, Square._, Square._, Square.B],
  [Square.Y, Square.B, Square.G, Square.R, Square.W, Square.B, Square.Y, Square.R, Square.G],
  [Square.R, Square._, Square._, Square._, Square.Y, Square._, Square._, Square._, Square.R],
  [Square.G, Square._, Square._, Square._, Square.R, Square._, Square._, Square._, Square.Y],
  [Square.B, Square._, Square._, Square._, Square.G, Square._, Square._, Square._, Square.B],
  [Square.W, Square.Y, Square.R, Square.G, Square.B, Square.Y, Square.R, Square.G, Square.W],
];
