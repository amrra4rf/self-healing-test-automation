import { DatePipe } from '@angular/common';
import { Component, computed, inject, signal } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { Observable, catchError, map, of, startWith, switchMap } from 'rxjs';
import { AppState } from '../../core/app-state';
import { TestRunDto } from '../../core/models/models';
import { RunsGateway } from '../../core/runs-gateway';

type View =
  | { kind: 'loading' }
  | { kind: 'empty' }
  | { kind: 'error' }
  | { kind: 'ready'; run: TestRunDto };

@Component({
  selector: 'app-dashboard-page',
  imports: [DatePipe, RouterLink],
  templateUrl: './dashboard-page.html',
  styleUrl: './dashboard-page.scss',
})
export class DashboardPage {
  private route = inject(ActivatedRoute);
  private gateway = inject(RunsGateway);
  private state = inject(AppState);

  // /dashboard/:runId shows that run; /dashboard alone shows the last run started in this session
  private view = toSignal(
    this.route.paramMap.pipe(
      map((p) => p.get('runId') ?? this.state.lastRunId()),
      switchMap((runId): Observable<View> => {
        if (!runId) return of<View>({ kind: 'empty' });
        return this.gateway.getRun(runId).pipe(
          map((run): View => ({ kind: 'ready', run })),
          startWith({ kind: 'loading' } as View),
          catchError(() => of<View>({ kind: 'error' })),
        );
      }),
    ),
    { initialValue: { kind: 'loading' } as View },
  );

  kind = computed(() => this.view().kind);
  run = computed(() => {
    const v = this.view();
    return v.kind === 'ready' ? v.run : null;
  });

  // Attempt 1 is the agent's own run (it has the steps); attempts 2+ are retries of the saved script
  mainSteps = computed(() => this.run()?.attempts.find((a) => a.attemptNumber === 1)?.steps ?? []);
  retries = computed(() => this.run()?.attempts.filter((a) => a.attemptNumber > 1) ?? []);
  retriesPassed = computed(() => this.retries().filter((a) => a.outcome === 'Passed').length);

  copied = signal(false);

  copyScript() {
    const text = this.run()?.script?.text;
    if (!text) return;
    navigator.clipboard
      .writeText(text)
      .then(() => {
        this.copied.set(true);
        setTimeout(() => this.copied.set(false), 1500);
      })
      .catch(() => {});
  }

  exportJson() {
    const r = this.run();
    if (!r) return;
    const blob = new Blob([JSON.stringify(r, null, 2)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `run-${r.runId}.json`;
    a.click();
    URL.revokeObjectURL(a.href);
  }
}