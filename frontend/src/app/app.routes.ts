import { Routes } from '@angular/router';

const loadDashboard = () =>
  import('./features/dashboard/dashboard-page').then((m) => m.DashboardPage);

export const routes: Routes = [
  {
    path: '',
    loadComponent: () => import('./shell/shell').then((m) => m.Shell),
    children: [
      { path: '', pathMatch: 'full', redirectTo: 'agent' },
      {
        path: 'agent',
        loadComponent: () => import('./features/agent/agent-page').then((m) => m.AgentPage),
      },
      { path: 'dashboard', loadComponent: loadDashboard },
      { path: 'dashboard/:runId', loadComponent: loadDashboard },
    ],
  },
  { path: '**', redirectTo: '' },
];