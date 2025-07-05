import { Component, ElementRef, input, output, viewChild } from '@angular/core';
import { Category, Color, Player, GridCoordinate } from '../common';

@Component({
  selector: 'app-board',
  imports: [],
  templateUrl: './board.html',
  styleUrl: './board.scss'
})
export class Board {
  running = false;
  boardSize: BoardSize = boardSize(80);

  gameBoardRef = viewChild.required<ElementRef<HTMLCanvasElement>>('gameBoard');
  gameBoard!: HTMLCanvasElement;
  ctx!: CanvasRenderingContext2D;

  players = input.required<Player[]>();
  currentPlayerId = input<number>();
  validMoveOptions = input<GridCoordinate[]>([]);

  boardClick = output<GridCoordinate>();

  ngOnInit() {
    // Just for testing
    this.players()[0].chips.add(Category.Red);
    this.players()[1].chips.add(Category.Yellow);
    this.players()[2].chips.add(Category.Green);
    this.players()[3].chips.add(Category.Blue);

    this.gameBoard = this.gameBoardRef().nativeElement;
    this.ctx = this.gameBoard.getContext('2d')!;
  
    this.setBoardSize(80);

    this.start();
  }

  ngOnDestroy() {
    this.running = false;
  }

  onBoardClick(event: MouseEvent) {
    const x = Math.floor(event.offsetX / this.boardSize.squareSize);
    const y = Math.floor(event.offsetY / this.boardSize.squareSize);
    this.boardClick.emit({ x, y });
  }

  start() {
    this.running = true;
    const step = (time: DOMHighResTimeStamp) => {
      if (this.running) {
        this.draw(time);
        requestAnimationFrame(step);
      }
    }

    step(Number(document.timeline.currentTime));
  }

  increaseBoardSize() {
    this.setBoardSize(this.boardSize.squareSize + 8);
  }

  decreaseBoardSize() {
    if (this.boardSize.squareSize > 40)
      this.setBoardSize(this.boardSize.squareSize - 8);
  }

  private setBoardSize(squareSize: number) {
    this.boardSize = boardSize(squareSize);
    // Clear d6 cache to allow them to be recomputed
    d6Cache.clear();
    this.gameBoard.height = this.boardSize.squareSize * 9;
    this.gameBoard.width = this.boardSize.squareSize * 9;
  }

  private draw(time: DOMHighResTimeStamp) {
    const { ctx, boardSize, players} = this;
    const { squareSize, halfSquareSize, quarterSquareSize } = boardSize;
    const tau = 2 * Math.PI;
    const lineWidth = 4;
    ctx.lineWidth = lineWidth;
    ctx.textRendering = "optimizeLegibility";

    ctx.clearRect(0, 0, this.gameBoard.width, this.gameBoard.height);

    // Draw each of the squares, first the color fill then the outline
    for (let x = 0; x < 9; x++) {
      for (let y = 0; y < 9; y++) {
        let square = boardColors[y][x];
        if (square === Square._) continue;
        ctx.fillStyle = square;
        ctx.fillRect(squareSize * x, squareSize * y, squareSize, squareSize);
        ctx.strokeRect(squareSize * x, squareSize * y, squareSize, squareSize);
      }
    }
    // Draw a rectangle around the whole board so the outer edges don't look too thin.
    ctx.lineWidth = lineWidth * 2;
    ctx.strokeRect(0, 0, squareSize * 9, squareSize * 9);

    ctx.lineWidth = lineWidth;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';

    ctx.fillStyle = 'black';
    ctx.font = '24px sans-serif';

    // Add HQ text
    ctx.fillText('HQ', squareSize * (4.5), squareSize * (0.5));
    ctx.fillText('HQ', squareSize * (0.5), squareSize * (4.5));
    ctx.fillText('HQ', squareSize * (8.5), squareSize * (4.5));
    ctx.fillText('HQ', squareSize * (4.5), squareSize * (8.5));

    // Dice in the corners
    this.drawCornerD6(0, 0);
    this.drawCornerD6(8, 0);
    this.drawCornerD6(0, 8);
    this.drawCornerD6(8, 8);

    players().forEach((player, index) => {
      let relX = index % 2;
      let relY = index >> 1;

      // Player pawns
      const circle = new Path2D();
      let radius = quarterSquareSize;
      if (this.currentPlayerId() === player.id) radius += Math.sin(time / 300) * 1.2;
      circle.arc((0.25 + (relX * 0.5) + player.x) * squareSize, (0.25 + (relY * 0.5) + player.y) * squareSize, radius, 0, tau);
      ctx.fillStyle = player.color;
      ctx.fill(circle);
      ctx.lineWidth = lineWidth * 0.5;
      ctx.stroke(circle);

      // Player Name
      ctx.fillStyle = 'black';
      ctx.font = '24px sans-serif';
      ctx.fillText(player.name, squareSize * (2.5 + relX * 4), squareSize * (1.5 + relY * 4));

      // Chip "Inventory"
      ctx.lineWidth = lineWidth;
      this.drawChipSquare(player, relX, relY);
    });

    this.validMoveOptions().forEach(({x, y}) => {
      const circle = new Path2D();
      const circleRadius = squareSize * 0.25 + squareSize * 0.25 * (Math.sin(time / 300) / 2 + 0.5);
      circle.arc((x + 0.5) * squareSize, (y + 0.5) * squareSize, circleRadius, 0, 2 * Math.PI);

      const dot = new Path2D();
      const dotRadius = circleRadius / 2;
      dot.arc((x + 0.5) * squareSize, (y + 0.5) * squareSize, dotRadius, 0, 2 * Math.PI);

      ctx.lineWidth = 3;
      ctx.strokeStyle = 'black';
      ctx.stroke(circle);
      ctx.fillStyle = 'black';
      ctx.fill(dot);
    });
  }

  /**
   * Draws a d6 on its 6 side in the specified grid square
   * @param ctx Rendering context
   * @param boardX X axis grid index (0-8)
   * @param boardY Y axis grid index (0-8)
   * @param boardSize 
   */
  private drawCornerD6(boardX: number, boardY: number) {
    // Since the dots are always in the same place, we can cache so we don't need to recalculate the dots every time.
    const key = boardX + boardY * 9;
    if (!d6Cache.has(key)) {
      d6Cache.set(key, this.getD6aFn(boardX, boardY))
    }

    d6Cache.get(key)!(this.ctx);
  }

  /**
   * Factory for functions that draw dice in the corners
   * @param boardX X axis grid index (0-8)
   * @param boardY Y axis grid index (0-8)
   * @returns A cacheable function that will draw a d6 on its 6 side in the specified grid square.
   */
  private getD6aFn(boardX: number, boardY: number ): (ctx: CanvasRenderingContext2D) => void {
    const { boardSize } = this;
    const { squareSize, halfSquareSize } = boardSize;
    const rectX = (0.25 + boardX) * squareSize;
    const rectY = (0.25 + boardY) * squareSize;
    const centerX = (0.5 + boardX) * squareSize;
    const centerY = (0.5 + boardY) * squareSize;
    const dotOffset = squareSize / 7;
    const dots = [0,1,2,3,4,5].map(dotNum => {
      const dot = new Path2D()
      const dotX = dotNum % 2 === 0 ? centerX - dotOffset : centerX + dotOffset;
      let dotY = centerY;
      switch (dotNum % 3) {
        case 0:
          dotY -= dotOffset;
          break;
        case 2:
          dotY += dotOffset;
          break;
        default:
          break;
      }
      dot.arc(dotX, dotY, squareSize / 18, 0, Math.PI * 2);
      return dot;
    });
    return (ctx: CanvasRenderingContext2D) => {
      ctx.lineWidth = 4;
      ctx.strokeStyle = 'black';
      ctx.strokeRect(rectX, rectY, halfSquareSize, halfSquareSize);
      ctx.fillStyle = 'black';
      dots.forEach(dot => ctx.fill(dot));
    };
  }

  /**
   * Draws the chip "inventory" for a player
   * @param player 
   * @param relX 
   * @param relY 
   */
  private drawChipSquare(player: Player, relX: number, relY: number) {
    const { ctx, boardSize } = this;
    const { squareSize, halfSquareSize } = boardSize;
    const chipSquareX = squareSize * (2 + relX * 4);
    const chipSquareY = squareSize * (2 + relY * 4);

    ctx.fillStyle = player.color;
    ctx.fillRect(chipSquareX - squareSize * 0.25, chipSquareY - squareSize * 0.25, squareSize * 1.5, squareSize * 1.5)
    ctx.strokeRect(chipSquareX - squareSize * 0.25, chipSquareY - squareSize * 0.25, squareSize * 1.5, squareSize * 1.5)
    
    if (player.chips.has(Category.Red))
      ctx.fillStyle = Color.Red;
    else
      ctx.fillStyle = 'white';
    ctx.fillRect(chipSquareX, chipSquareY, halfSquareSize, halfSquareSize);
    ctx.strokeRect(chipSquareX, chipSquareY, halfSquareSize, halfSquareSize);

    if (player.chips.has(Category.Yellow))
      ctx.fillStyle = Color.Yellow;
    else
      ctx.fillStyle = 'white';
    ctx.fillRect(chipSquareX + halfSquareSize, chipSquareY, halfSquareSize, halfSquareSize);
    ctx.strokeRect(chipSquareX + halfSquareSize, chipSquareY, halfSquareSize, halfSquareSize);

    if (player.chips.has(Category.Green))
      ctx.fillStyle = Color.Green;
    else
      ctx.fillStyle = 'white';
    ctx.fillRect(chipSquareX, chipSquareY + halfSquareSize, halfSquareSize, halfSquareSize);
    ctx.strokeRect(chipSquareX, chipSquareY + halfSquareSize, halfSquareSize, halfSquareSize);

    if (player.chips.has(Category.Blue))
      ctx.fillStyle = Color.Blue;
    else
      ctx.fillStyle = 'white';
    ctx.fillRect(chipSquareX + halfSquareSize, chipSquareY + halfSquareSize, halfSquareSize, halfSquareSize);
    ctx.strokeRect(chipSquareX + halfSquareSize, chipSquareY + halfSquareSize, halfSquareSize, halfSquareSize);
  }
}

/**
 * Factory for functions that draw dice in the corners
 * @param boardX X axis grid index (0-8)
 * @param boardY Y axis grid index (0-8)
 * @param boardSize 
 * @returns A cacheable function that will draw a d6 on its 6 side in the specified grid square.
 */
function getD6aFn(boardX: number, boardY: number, boardSize: BoardSize): (ctx: CanvasRenderingContext2D) => void {
  const { squareSize, halfSquareSize, quarterSquareSize } = boardSize;
  const rectX = (0.25 + boardX) * squareSize;
  const rectY = (0.25 + boardY) * squareSize;
  const centerX = (0.5 + boardX) * squareSize;
  const centerY = (0.5 + boardY) * squareSize;
  const dotOffset = squareSize / 7;
  const dots = [0,1,2,3,4,5].map(dotNum => {
    const dot = new Path2D()
    const dotX = dotNum % 2 === 0 ? centerX - dotOffset : centerX + dotOffset;
    let dotY = centerY;
    switch (dotNum % 3) {
      case 0:
        dotY -= dotOffset;
        break;
      case 2:
        dotY += dotOffset;
        break;
      default:
        break;
    }
    dot.arc(dotX, dotY, squareSize / 18, 0, Math.PI * 2);
    return dot;
  });
  return (ctx: CanvasRenderingContext2D) => {
    ctx.lineWidth = 4;
    ctx.strokeStyle = 'black';
    ctx.strokeRect(rectX, rectY, halfSquareSize, halfSquareSize);
    ctx.fillStyle = 'black';
    dots.forEach(dot => ctx.fill(dot));
  };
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

function boardSize(squareSize: number): BoardSize {
  return {
    squareSize,
    halfSquareSize: squareSize / 2,
    quarterSquareSize: squareSize / 4,
  }
}

interface BoardSize {
  squareSize: number;
  halfSquareSize: number;
  quarterSquareSize: number;
}