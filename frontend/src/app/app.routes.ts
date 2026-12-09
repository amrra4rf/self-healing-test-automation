import { Routes } from '@angular/router';

export const routes: Routes = [
  { path: '', pathMatch: 'full', redirectTo: 'agent' },
  {
    path: 'agent',
    loadComponent: () => import('./features/agent/agent-page').then((m) => m.AgentPage),
  },
];