import { Routes } from '@angular/router';
import { Game } from './pages/game/game';
import { Editor } from './pages/editor/editor';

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
