import { Observable } from 'rxjs';
import { CreateTestRunRequest, CreateTestRunResponse, RunEvent, TestRunDto } from './models/models' ;

export abstract class RunsGateway {
  abstract startRun(req: CreateTestRunRequest): Observable<CreateTestRunResponse>;
  abstract getRun(runId: string): Observable<TestRunDto>;
  abstract watchRun(runId: string): Observable<RunEvent>;
}