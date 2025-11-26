import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';

@Component({
  selector: 'app-reports',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="reports-container">
      <h1>Reports</h1>
      <p>This is the reports component.</p>
    </div>
  `,
  styles: [`
    .reports-container {
      padding: 20px;
    }
    
    h1 {
      color: #333;
      margin-bottom: 20px;
    }
  `]
})
export class ReportsComponent {

}
