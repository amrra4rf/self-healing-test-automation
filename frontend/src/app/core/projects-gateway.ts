import { Observable } from 'rxjs';
import { ProjectDto } from './models/models';

export abstract class ProjectsGateway {
  abstract getProjects(): Observable<ProjectDto[]>;
}