import { Injectable } from '@angular/core';
import { Observable, delay, of } from 'rxjs';
import { CreateTestRunRequest, CreateTestRunResponse, RunEvent, StepDto, TestRunDto } from './models/models';
import { RunsGateway } from './runs-gateway';

const STEPS = [
  { step: 'Open the SauceDemo login page', result: 'The page opened with title Swag Labs and displayed the login form.' },
  { step: 'Enter the standard_user credentials', result: 'Filled the username and the password.' },
  { step: 'Submit the login form', result: 'Clicked the Login button.' },
  { step: 'Verify successful login', result: 'The browser navigated to /inventory.html and the Products heading was visible.' },
];

const REASON = 'The login succeeded: the browser navigated to /inventory.html and the Products heading was visible.';

// Fake "browser view". PNG data URLs pass Angular's sanitizer; SVG data URLs do not.
function fakeScreenshot(text: string): string {
  const c = document.createElement('canvas');
  c.width = 640;
  c.height = 400;
  const g = c.getContext('2d')!;
  g.fillStyle = '#f3f4f6';
  g.fillRect(0, 0, 640, 400);
  g.fillStyle = '#111827';
  g.font = '20px sans-serif';
  g.fillText('Fake browser view', 24, 40);
  g.font = '16px sans-serif';
  g.fillText(text, 24, 80);
  return c.toDataURL('image/png');
}

@Injectable()
export class MockRunsGateway extends RunsGateway {
  startRun(_req: CreateTestRunRequest): Observable<CreateTestRunResponse> {
    return of({
      runId: crypto.randomUUID(),
      testCaseId: crypto.randomUUID(),
      status: 'Queued' as const,
    }).pipe(delay(300));
  }

  getRun(runId: string): Observable<TestRunDto> {
    const steps = STEPS.map((s, i): StepDto => ({
      stepIndex: i + 1,
      description: s.step,
      status: 'Passed',
      result: s.result,
      errorMessage: null,
    }));
    const url = 'https://www.saucedemo.com/inventory.html';
    return of<TestRunDto>({
      runId,
      testCaseId: crypto.randomUUID(),
      testCaseName: 'Log in to SauceDemo as standard_user',
      status: 'Finished',
      outcome: 'Passed',
      reason: REASON,
      startedAt: new Date().toISOString(),
      finishedAt: new Date().toISOString(),
      summary: { stepsPassed: 4, stepsTotal: 4, attempts: 3 },
      script: {
        scriptVersionId: crypto.randomUUID(),
        versionNumber: 1,
        source: 'Generated',
        text: "await page.goto('https://www.saucedemo.com')\nawait page.locator('#user-name').fill('standard_user')\nawait page.locator('#password').fill('{{PASSWORD}}')\nawait page.locator('#login-button').click()\nassert page.url.endswith('/inventory.html')",
      },
      attempts: [
        { attemptNumber: 1, outcome: 'Passed', url, pageTitle: 'Swag Labs', steps },
        { attemptNumber: 2, outcome: 'Passed', url, pageTitle: 'Swag Labs', steps: [] },
        { attemptNumber: 3, outcome: 'Passed', url, pageTitle: 'Swag Labs', steps: [] },
      ],
    }).pipe(delay(200));
  }

  watchRun(runId: string): Observable<RunEvent> {
    return new Observable<RunEvent>((sub) => {
      const timers: ReturnType<typeof setTimeout>[] = [];
      const at = (ms: number, ev: RunEvent) => timers.push(setTimeout(() => sub.next(ev), ms));

      let t = 500;
      at(t, { type: 'RunStatusChanged', runId, status: 'Running' });

      STEPS.forEach((s, i) => {
        t += 800;
        at(t, { type: 'StepStarted', runId, attemptNumber: 1, stepIndex: i + 1, description: s.step });
        at(t, { type: 'ScreenshotUpdated', runId, image: fakeScreenshot(s.step), takenAt: new Date().toISOString() });
        t += 1200;
        at(t, { type: 'StepCompleted', runId, attemptNumber: 1, stepIndex: i + 1, status: 'Passed', result: s.result, errorMessage: null });
      });

      t += 600;
      at(t, { type: 'RunFinished', runId, outcome: 'Passed', reason: REASON });
      timers.push(setTimeout(() => sub.complete(), t + 100));

      return () => timers.forEach(clearTimeout);
    });
  }
}