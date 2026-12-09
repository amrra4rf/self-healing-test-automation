import { Injectable, computed, inject, signal } from '@angular/core';
import { ProjectDto } from './models/models';
import { ProjectsGateway } from './projects-gateway';

const COLLAPSED_KEY = 'sidebarCollapsed';

function readCollapsed(): boolean {
  try {
    return localStorage.getItem(COLLAPSED_KEY) === 'true';
  } catch {
    return false;
  }
} 

@Injectable({ providedIn: 'root' })
export class AppState {
  private gateway = inject(ProjectsGateway);

  projects = signal<ProjectDto[]>([]);
  selectedId = signal<string | null>(null);
  selected = computed(() => this.projects().find((p) => p.id === this.selectedId()) ?? null);

  // The sidebar's "+ New test" bumps this; the agent page listens and resets itself
  newTestTick = signal(0);
  lastRunId = signal<string | null>(null);
  sidebarCollapsed = signal(readCollapsed());

toggleSidebar() {
  this.sidebarCollapsed.update((v) => !v);
  try {
    localStorage.setItem(COLLAPSED_KEY, String(this.sidebarCollapsed()));
  } catch {
    /* storage unavailable: keep the state in memory only */
  }
}

  constructor() {
    this.gateway.getProjects().subscribe({
      next: (list) => {
        this.projects.set(list);
        if (list.length > 0 && this.selectedId() === null) this.selectedId.set(list[0].id);
      },
      error: () => this.projects.set([]),
    });
  }

  select(id: string) {
    this.selectedId.set(id);
  }

  requestNewTest() {
    this.newTestTick.update((n) => n + 1);
  }
}