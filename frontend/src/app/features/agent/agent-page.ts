import { Component, OnDestroy, computed, effect, inject, signal, untracked } from '@angular/core';
import { Subscription } from 'rxjs';
import { Outcome, RunEvent, RunStatus, StepStatus } from '../../core/models/models';
import { RunsGateway } from '../../core/runs-gateway';
import { RouterLink } from '@angular/router';

import { AppState } from '../../core/app-state';

interface LiveStep {
  index: number;
  description: string;
  status: StepStatus | 'Running';
  result: string | null;
}

// // Placeholder until the sidebar lets the user pick a project
// const DEMO_PROJECT_ID = '00000000-0000-0000-0000-000000000000';



@Component({
  selector: 'app-agent-page',
  templateUrl: './agent-page.html' ,
  styleUrl: './agent-page.scss',
  imports: [RouterLink],
})
export class AgentPage implements OnDestroy {
  private gateway = inject(RunsGateway);
  private sub?: Subscription;

protected readonly state = inject(AppState);

constructor() {
  // "+ New test" in the sidebar resets this page
  effect(() => {
    this.state.newTestTick();
    untracked(() => this.clear());
  });
}


  url = signal('https://www.saucedemo.com');
  instructions = signal('Log in as standard_user and verify the Products page');

  status = signal<RunStatus | null>(null);
  outcome = signal<Outcome | null>(null);
  reason = signal<string | null>(null);
  error = signal<string | null>(null);
  steps = signal<LiveStep[]>([]);
  screenshot = signal<string | null>(null);
  runId = signal<string | null>(null);

  busy = computed(() => this.status() === 'Queued' || this.status() === 'Running');
  // canStart = computed(
  //   () => !this.busy() && this.url().trim().length > 0 && this.instructions().trim().length > 0,
  // );
  canStart = computed(
  () =>
    !this.busy() &&
    this.state.selectedId() !== null &&
    this.url().trim().length > 0 &&
    this.instructions().trim().length > 0,
);
  statusLabel = computed(() => this.outcome() ?? this.status() ?? '');
  runTitle = computed(() => {
    const t = this.instructions().trim();
    return t.length > 60 ? t.slice(0, 60) + '…' : t;
  });

  start() {
    if (!this.canStart()) return;
    this.clear();

    this.gateway
      .startRun({ projectId: this.state.selectedId()!, url: this.url(), instructions: this.instructions() })
      .subscribe({
        next: (res) => {
           this.status.set(res.status);
           this.runId.set(res.runId);
           this.state.lastRunId.set(res.runId);
           this.watch(res.runId);
          },
        error: () => this.error.set('Could not start the run.'),
      });
  }

  newTest() {
    this.clear();
  }

  private clear() {
    this.sub?.unsubscribe();
    this.status.set(null);
    this.outcome.set(null);
    this.reason.set(null);
    this.error.set(null);
    this.steps.set([]);
    this.screenshot.set(null);
    this.runId.set(null);
  }

  private watch(runId: string) {
    this.sub = this.gateway.watchRun(runId).subscribe({
      next: (ev) => this.apply(ev),
      error: () => this.error.set('Lost the connection to the server.'),
    });
  }

  private apply(ev: RunEvent) {
    switch (ev.type) {
      case 'RunStatusChanged':
        this.status.set(ev.status);
        break;
      case 'StepStarted':
        this.steps.update((list) => [
          ...list,
          { index: ev.stepIndex, description: ev.description, status: 'Running', result: null },
        ]);
        break;
      case 'StepCompleted':
        this.steps.update((list) =>
          list.map((s) => (s.index === ev.stepIndex ? { ...s, status: ev.status, result: ev.result } : s)),
        );
        break;
      case 'ScreenshotUpdated':
        this.screenshot.set(ev.image);
        break;
      case 'RunFinished':
        this.status.set('Finished');
        this.outcome.set(ev.outcome);
        this.reason.set(ev.reason);
        break;
      case 'RunFailed':
        this.status.set('Finished');
        this.outcome.set('Error');
        this.error.set(ev.errorMessage);
        break;
    }
  }

  ngOnDestroy() {
    this.sub?.unsubscribe();
  }
}