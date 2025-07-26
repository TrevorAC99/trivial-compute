export enum Color {
  Red = '#ff0000',
  Blue = '#00bfff',
  Green = '#03f200',
  Yellow = '#fff600'
}

export interface Player {
  id: number;
  name: string;
  color: Color;
  chips: Set<Category>;
  x: number;
  y: number;
}

export enum Category {
  Red,
  Blue,
  Green,
  Yellow,
}

export interface GridCoordinate {
  x: number;
  y: number;
}

export interface BoardClickEvent extends GridCoordinate {
  horizontal: 'left' | 'right';
  vertical: 'top' | 'bottom';
}

