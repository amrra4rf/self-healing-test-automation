import { ApplicationConfig, provideBrowserGlobalErrorListeners } from '@angular/core';
import { provideRouter } from '@angular/router';
import { routes } from './app.routes';
import { RunsGateway } from './core/runs-gateway';
import { MockRunsGateway } from './core/mock-runs-gateway';
import { ProjectsGateway } from './core/projects-gateway';
import { MockProjectsGateway } from './core/mock-projects-gateway';

export const appConfig: ApplicationConfig = {
  providers: [
    provideBrowserGlobalErrorListeners(),
    { provide: RunsGateway, useClass: MockRunsGateway },
    { provide: ProjectsGateway, useClass: MockProjectsGateway },
    provideRouter(routes)
  ]
};
