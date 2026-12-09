export type RunStatus = 'Queued' | 'Running' | 'Finished';
export type Outcome = 'Passed' | 'Failed' | 'Error';
export type StepStatus = 'Passed' | 'Failed' | 'Skipped';
export type ScriptSource = 'Generated' | 'Healed';

export interface CreateTestRunRequest {
  projectId: string;
  url: string;
  instructions: string;
}

export interface CreateTestRunResponse {
  runId: string;
  testCaseId: string;
  status: RunStatus;
}

export interface StepDto {
  stepIndex: number;
  description: string;
  status: StepStatus | null;
  result: string | null;
  errorMessage: string | null;
}

export interface AttemptDto {
  attemptNumber: number;
  outcome: Outcome | null;
  url: string | null;
  pageTitle: string | null;
  steps: StepDto[];
}

export interface ScriptDto {
  scriptVersionId: string;
  versionNumber: number;
  source: ScriptSource;
  text: string;
}

export interface TestRunDto {
  runId: string;
  testCaseId: string;
  testCaseName: string;
  status: RunStatus;
  outcome: Outcome | null;
  reason: string | null;
  startedAt: string | null;
  finishedAt: string | null;
  summary: { stepsPassed: number; stepsTotal: number; attempts: number };
  script: ScriptDto | null;
  attempts: AttemptDto[];
}
export interface ProjectDto {
  id: string;
  name: string;
  testCount: number;
}

// Live events pushed by SignalR (one object per event, camelCase fields)
export type RunEvent =
  | { type: 'RunStatusChanged'; runId: string; status: RunStatus }
  | { type: 'StepStarted'; runId: string; attemptNumber: number; stepIndex: number; description: string }
  | { type: 'StepCompleted'; runId: string; attemptNumber: number; stepIndex: number; status: StepStatus; result: string | null; errorMessage: string | null }
  | { type: 'ScreenshotUpdated'; runId: string; image: string; takenAt: string }
  | { type: 'RunFinished'; runId: string; outcome: Outcome; reason: string }
  | { type: 'RunFailed'; runId: string; errorMessage: string };