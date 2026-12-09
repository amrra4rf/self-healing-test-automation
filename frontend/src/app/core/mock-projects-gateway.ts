import { Injectable } from '@angular/core';
import { Observable, delay, of } from 'rxjs';
import { ProjectDto } from './models/models';
import { ProjectsGateway } from './projects-gateway';

const PROJECTS: ProjectDto[] = [
  { id: 'techmart-storefront', name: 'TechMart storefront', testCount: 12 },
  { id: 'checkout-flow', name: 'Checkout flow', testCount: 8 },
  { id: 'admin-login', name: 'Admin login', testCount: 5 },
  { id: 'search-regression', name: 'Search regression', testCount: 21 },
  { id: 'mobile-onboarding', name: 'Mobile onboarding', testCount: 3 },
];

@Injectable()
export class MockProjectsGateway extends ProjectsGateway {
  getProjects(): Observable<ProjectDto[]> {
    return of(PROJECTS).pipe(delay(150));
  }
}