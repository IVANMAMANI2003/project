import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';

@Component({
  selector: 'app-attendance',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="attendance-container">
      <h1>Attendance Management</h1>
      <p>This is the attendance management component.</p>
    </div>
  `,
  styles: [`
    .attendance-container {
      padding: 20px;
    }
    
    h1 {
      color: #333;
      margin-bottom: 20px;
    }
  `]
})
export class AttendanceComponent {

}
