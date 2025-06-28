import { Routes } from '@angular/router';
import { Game } from './game/game';
import { Editor } from './editor/editor';

export const routes: Routes = [
  {
    path: 'game',
    component: Game,
  },
  {
    path: 'editor',
    component: Editor,
  },
  {
    path: '**',
    redirectTo: 'game',
  }
];
