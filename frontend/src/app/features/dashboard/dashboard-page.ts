import { Component } from '@angular/core';

@Component({
  selector: 'app-dashboard-page',
  template: `
    <main style="padding: 32px 24px">
      <h2 style="margin-top: 0">Dashboard</h2>
      <p style="color: var(--muted)">
        Coming next: run result, steps, attempts and the generated script.
      </p>
    </main>
  `,
})
export class DashboardPage {}