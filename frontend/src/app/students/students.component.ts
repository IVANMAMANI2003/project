import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { Router } from '@angular/router';
import { Student } from '../models/student.model';
import { PhotoService } from '../services/photo.service';
import { StudentService } from '../services/student.service';

@Component({
  selector: 'app-students',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="students-container">
      <div class="header">
        <h1>Gestión de Estudiantes</h1>
        <div class="header-actions">
          <button (click)="goToRegistration()" class="btn btn-primary">
            ➕ Registrar Nuevo Estudiante
          </button>
        </div>
        <div class="stats">
          <div class="stat-card">
            <h3>{{ totalStudents }}</h3>
            <p>Total Estudiantes</p>
          </div>
          <div class="stat-card">
            <h3>{{ activeStudents }}</h3>
            <p>Activos</p>
          </div>
        </div>
      </div>

      <div class="loading" *ngIf="loading">
        <p>🔄 Cargando estudiantes...</p>
      </div>

      <div class="error" *ngIf="error">
        <p>❌ Error: {{ error }}</p>
        <button (click)="loadStudents()">🔄 Reintentar</button>
      </div>

      <div class="students-list" *ngIf="!loading && !error">
        <div class="student-card" *ngFor="let student of students">
          <div class="student-photo">
            <img [src]="getStudentPhotoUrl(student)" 
                 [alt]="student.firstName + ' ' + student.lastName"
                 (error)="onImageError($event)"
                 class="photo">
          </div>
          <div class="student-info">
            <h3>{{ student.firstName }} {{ student.lastName }}</h3>
            <p><strong>Código:</strong> {{ student.studentCode }}</p>
            <p><strong>Email:</strong> {{ student.email }}</p>
            <p><strong>Carrera:</strong> {{ student.career }}</p>
            <p><strong>Semestre:</strong> {{ student.semester }}</p>
            <p><strong>Estado:</strong> 
              <span [class]="student.isActive ? 'active' : 'inactive'">
                {{ student.isActive ? 'Activo' : 'Inactivo' }}
              </span>
            </p>
          </div>
        </div>
      </div>

      <div class="no-students" *ngIf="!loading && !error && students.length === 0">
        <p>📝 No hay estudiantes registrados</p>
      </div>
    </div>
  `,
  styles: [`
    .students-container {
      padding: 20px;
      max-width: 1200px;
      margin: 0 auto;
    }
    
    .header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 30px;
      flex-wrap: wrap;
    }
    
    .header-actions {
      margin-bottom: 20px;
    }
    
    .btn {
      padding: 12px 24px;
      border: none;
      border-radius: 8px;
      font-size: 16px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.3s;
    }
    
    .btn-primary {
      background: #007bff;
      color: white;
    }
    
    .btn-primary:hover {
      background: #0056b3;
    }
    
    h1 {
      color: #333;
      margin: 0;
    }
    
    .stats {
      display: flex;
      gap: 20px;
    }
    
    .stat-card {
      background: #f8f9fa;
      padding: 15px 20px;
      border-radius: 8px;
      text-align: center;
      border: 1px solid #e9ecef;
    }
    
    .stat-card h3 {
      margin: 0;
      font-size: 24px;
      color: #007bff;
    }
    
    .stat-card p {
      margin: 5px 0 0 0;
      color: #666;
      font-size: 14px;
    }
    
    .loading, .error, .no-students {
      text-align: center;
      padding: 40px;
      color: #666;
    }
    
    .error {
      color: #dc3545;
    }
    
    .error button {
      background: #007bff;
      color: white;
      border: none;
      padding: 10px 20px;
      border-radius: 5px;
      cursor: pointer;
      margin-top: 10px;
    }
    
    .students-list {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
      gap: 20px;
    }
    
    .student-card {
      background: white;
      border: 1px solid #e9ecef;
      border-radius: 8px;
      padding: 20px;
      box-shadow: 0 2px 4px rgba(0,0,0,0.1);
      transition: transform 0.2s;
      display: flex;
      gap: 20px;
      align-items: flex-start;
    }
    
    .student-photo {
      flex-shrink: 0;
    }
    
    .photo {
      width: 80px;
      height: 80px;
      border-radius: 50%;
      object-fit: cover;
      border: 3px solid #e9ecef;
    }
    
    .student-info {
      flex: 1;
    }
    
    .student-card:hover {
      transform: translateY(-2px);
      box-shadow: 0 4px 8px rgba(0,0,0,0.15);
    }
    
    .student-info h3 {
      margin: 0 0 15px 0;
      color: #333;
      font-size: 18px;
    }
    
    .student-info p {
      margin: 8px 0;
      color: #666;
      font-size: 14px;
    }
    
    .active {
      color: #28a745;
      font-weight: bold;
    }
    
    .inactive {
      color: #dc3545;
      font-weight: bold;
    }
    
    @media (max-width: 768px) {
      .header {
        flex-direction: column;
        align-items: flex-start;
      }
      
      .stats {
        margin-top: 20px;
        width: 100%;
        justify-content: space-around;
      }
    }
  `]
})
export class StudentsComponent implements OnInit {
  students: Student[] = [];
  loading = false;
  error: string | null = null;
  totalStudents = 0;
  activeStudents = 0;

  constructor(
    private studentService: StudentService,
    private photoService: PhotoService,
    private router: Router
  ) {}

  ngOnInit() {
    this.loadStudents();
  }

  loadStudents() {
    this.loading = true;
    this.error = null;
    
    this.studentService.getStudents().subscribe({
      next: (data) => {
        this.students = data;
        this.totalStudents = data.length;
        this.activeStudents = data.filter(s => s.isActive).length;
        this.loading = false;
      },
      error: (err) => {
        this.error = 'No se pudieron cargar los estudiantes. Verifica que el backend esté funcionando.';
        this.loading = false;
        console.error('Error loading students:', err);
      }
    });
  }

  getStudentPhotoUrl(student: Student): string {
    // Si el estudiante tiene una foto de perfil, usarla
    if (student.profileImagePath) {
      return `http://localhost:8080/api${student.profileImagePath}`;
    }
    // Si no, usar el servicio de fotos
    return this.photoService.getStudentPhotoUrl(student.id);
  }

  onImageError(event: any) {
    // Si falla la carga de la imagen, mostrar una imagen por defecto
    event.target.src = 'assets/default-student.svg';
  }

  goToRegistration() {
    this.router.navigate(['/student-registration']);
  }
}
