import {Component, OnDestroy, OnInit} from '@angular/core';
import {PlayScreen} from '../../pages/game/play-screen/play-screen';
import {ReactiveFormsModule} from '@angular/forms';
import {DatePipe} from '@angular/common';
import {Subject} from 'rxjs';
import {PlayerResponse} from './player.model';

export interface GameCreate {
  category_ids: number[];
}

export interface GameResponse {
    id: number;
    current_turn: number;
    is_finished: boolean;
    category_ids: number[];
    players: PlayerResponse[];
}

export interface TurnResponse {
  player: any;
  turn_index: number;
}

export interface MoveResponse {
  question: any;
  category_id: number;
  destination: [number, number];
  valid_moves: Record<string, [number, number][]>;
  victory: boolean;
}

export interface RollResponse {
  value: number;
  valid_moves: [number, number][];
}

export interface GameMoveEvent {
  playerId: number;
  destination: [number, number];
}


export interface GameUpdate {
  type: 'move' | 'roll' | 'answer' | 'victory' | 'turn';
  timestamp: Date;
  message: string;
  playerId: number;
  details?: any;
}

export interface GameStats {
  totalMoves: number;
  questionsAnswered: number;
  correctAnswers: number;
  currentRound: number;
  timeElapsed: string;
}
