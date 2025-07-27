import { Routes } from '@angular/router';
import { Game } from './pages/game/game';
import { Editor } from './pages/editor/editor';
import { Home } from './pages/home/home';

export const routes: Routes = [
  {
    path: '',
    component: Home,
  },
  {
    path: 'game',
    children: [
      {
        path: '',
        component: Game
      },
      {
        path: ':id',
        component: Game
      }
    ]
  },
  {
    path: 'editor',
    component: Editor,
  },
  {
    path: '**',
    redirectTo: '',
    pathMatch: 'full'
  }
];
