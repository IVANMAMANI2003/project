import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatGridListModule } from '@angular/material/grid-list';
import { MatIconModule } from '@angular/material/icon';
import { RouterModule } from '@angular/router';
import { AttendanceService } from '../services/attendance.service';
import { StudentService } from '../services/student.service';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatGridListModule,
    MatIconModule,
    MatButtonModule,
    RouterModule
  ],
  template: `
    <div class="dashboard-container" >
      <h1>Dashboard - Sistema de Asistencia UPeU</h1>
      
      <div class="stats-grid">
        <mat-card class="stat-card">
          <mat-card-header>
            <mat-card-title>
              <mat-icon>people</mat-icon>
              Total Estudiantes
            </mat-card-title>
          </mat-card-header>
          <mat-card-content>
            <div class="stat-number">{{ totalStudents }}</div>
            <div class="stat-label">Estudiantes registrados</div>
          </mat-card-content>
        </mat-card>

        <mat-card class="stat-card">
          <mat-card-header>
            <mat-card-title>
              <mat-icon>event_available</mat-icon>
              Asistencias Hoy
            </mat-card-title>
          </mat-card-header>
          <mat-card-content>
            <div class="stat-number">{{ todayAttendances }}</div>
            <div class="stat-label">Asistencias registradas</div>
          </mat-card-content>
        </mat-card>

        <mat-card class="stat-card">
          <mat-card-header>
            <mat-card-title>
              <mat-icon>face</mat-icon>
              Reconocimiento Facial
            </mat-card-title>
          </mat-card-header>
          <mat-card-content>
            <div class="stat-number">{{ facialAttendances }}</div>
            <div class="stat-label">Por reconocimiento facial</div>
          </mat-card-content>
        </mat-card>

        <mat-card class="stat-card">
          <mat-card-header>
            <mat-card-title>
              <mat-icon>mood</mat-icon>
              Emociones Detectadas
            </mat-card-title>
          </mat-card-header>
          <mat-card-content>
            <div class="stat-number">{{ emotionsDetected }}</div>
            <div class="stat-label">Análisis emocional</div>
          </mat-card-content>
        </mat-card>
      </div>

      <div class="actions-grid">
        <mat-card class="action-card">
          <mat-card-header>
            <mat-card-title>Gestión de Estudiantes</mat-card-title>
          </mat-card-header>
          <mat-card-content>
            <p>Registrar, editar y gestionar estudiantes del sistema</p>
            <button mat-raised-button color="primary" routerLink="/students">
              <mat-icon>people</mat-icon>
              Gestionar Estudiantes
            </button>
          </mat-card-content>
        </mat-card>

        <mat-card class="action-card">
          <mat-card-header>
            <mat-card-title>Asistencia Facial</mat-card-title>
          </mat-card-header>
          <mat-card-content>
            <p>Tomar asistencia usando reconocimiento facial y detección de emociones</p>
            <button mat-raised-button color="accent" routerLink="/facial-attendance">
              <mat-icon>face</mat-icon>
              Tomar Asistencia
            </button>
          </mat-card-content>
        </mat-card>

        <mat-card class="action-card">
          <mat-card-header>
            <mat-card-title>Reportes</mat-card-title>
          </mat-card-header>
          <mat-card-content>
            <p>Generar reportes de asistencias y análisis emocional</p>
            <button mat-raised-button color="warn" routerLink="/reports">
              <mat-icon>assessment</mat-icon>
              Ver Reportes
            </button>
          </mat-card-content>
        </mat-card>
      </div>
    </div>
  `,
  styles: [`
    .dashboard-container {
      max-width: 1200px;
      margin: 0 auto;
      z-index: 1000;
      position: relative;
    }
    
    h1 {
      color: #1976d2;
      margin-bottom: 30px;
    }
    
    .stats-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
      gap: 20px;
      margin-bottom: 30px;
    }
    
    .stat-card {
      text-align: center;
    }
    
    .stat-card mat-card-title {
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 10px;
    }
    
    .stat-number {
      font-size: 2.5em;
      font-weight: bold;
      color: #1976d2;
      margin: 10px 0;
    }
    
    .stat-label {
      color: #666;
      font-size: 0.9em;
    }
    
    .actions-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 20px;
    }
    
    .action-card {
      text-align: center;
    }
    
    .action-card button {
      margin-top: 15px;
    }
    
    .action-card p {
      color: #666;
      margin: 10px 0;
    }
  `]
})
export class DashboardComponent implements OnInit {
  totalStudents = 0;
  todayAttendances = 0;
  facialAttendances = 0;
  emotionsDetected = 0;

  constructor(
    private studentService: StudentService,
    private attendanceService: AttendanceService
  ) {}

  ngOnInit() {
    this.loadDashboardData();
  }

  loadDashboardData() {
    // Cargar estadísticas de estudiantes
    this.studentService.getStudents().subscribe({
      next: (students) => {
        this.totalStudents = students.length;
      },
      error: (error) => {
        console.error('Error loading students:', error);
        this.totalStudents = 0;
      }
    });

    // Cargar estadísticas de asistencias
    this.attendanceService.getTodayAttendances().subscribe({
      next: (attendances) => {
        this.todayAttendances = attendances.length;
        this.facialAttendances = attendances.filter(a => a.type === 'FACIAL_RECOGNITION').length;
        this.emotionsDetected = attendances.filter(a => a.emotionDetected).length;
      },
      error: (error) => {
        console.error('Error loading attendances:', error);
        this.todayAttendances = 0;
        this.facialAttendances = 0;
        this.emotionsDetected = 0;
      }
    });
  }
}
