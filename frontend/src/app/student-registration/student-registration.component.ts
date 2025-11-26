import { CommonModule } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { AfterViewInit, Component, ElementRef, OnInit, ViewChild } from '@angular/core';
import { FormBuilder, FormGroup, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatSnackBar } from '@angular/material/snack-bar';
import { Router } from '@angular/router';

interface StudentRegistration {
  studentCode: string;
  firstName: string;
  lastName: string;
  email: string;
  phone: string;
  semester: number;
  career: string;
  photos: string[];
}

@Component({
  selector: 'app-student-registration',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  template: `
    <div class="registration-container">
      <div class="header">
        <h1>📝 Registro de Nuevo Estudiante</h1>
        <p>Completa la información y toma fotos para el reconocimiento facial</p>
      </div>

      <form [formGroup]="studentForm" (ngSubmit)="onSubmit()" class="registration-form">
        <!-- Información Personal -->
        <div class="form-section">
          <h2>👤 Información Personal</h2>
          <div class="form-row">
            <div class="form-group">
              <label for="studentCode">Código de Estudiante *</label>
              <input 
                type="text" 
                id="studentCode" 
                formControlName="studentCode" 
                placeholder="Ej: UPEU2024001"
                class="form-control">
              <div class="error" *ngIf="studentForm.get('studentCode')?.invalid && studentForm.get('studentCode')?.touched">
                El código de estudiante es requerido
              </div>
            </div>
            <div class="form-group">
              <label for="career">Carrera *</label>
              <select id="career" formControlName="career" class="form-control">
                <option value="">Seleccionar carrera</option>
                <option value="Ingeniería de Sistemas">Ingeniería de Sistemas</option>
                <option value="Ingeniería Industrial">Ingeniería Industrial</option>
                <option value="Administración">Administración</option>
                <option value="Contabilidad">Contabilidad</option>
                <option value="Psicología">Psicología</option>
                <option value="Medicina">Medicina</option>
                <option value="Enfermería">Enfermería</option>
              </select>
              <div class="error" *ngIf="studentForm.get('career')?.invalid && studentForm.get('career')?.touched">
                La carrera es requerida
              </div>
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label for="firstName">Nombres *</label>
              <input 
                type="text" 
                id="firstName" 
                formControlName="firstName" 
                placeholder="Ej: Juan Carlos"
                class="form-control">
              <div class="error" *ngIf="studentForm.get('firstName')?.invalid && studentForm.get('firstName')?.touched">
                Los nombres son requeridos
              </div>
            </div>
            <div class="form-group">
              <label for="lastName">Apellidos *</label>
              <input 
                type="text" 
                id="lastName" 
                formControlName="lastName" 
                placeholder="Ej: Pérez García"
                class="form-control">
              <div class="error" *ngIf="studentForm.get('lastName')?.invalid && studentForm.get('lastName')?.touched">
                Los apellidos son requeridos
              </div>
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label for="email">Email *</label>
              <input 
                type="email" 
                id="email" 
                formControlName="email" 
                placeholder="Ej: juan.perez@upeu.edu.pe"
                class="form-control">
              <div class="error" *ngIf="studentForm.get('email')?.invalid && studentForm.get('email')?.touched">
                Email válido requerido
              </div>
            </div>
            <div class="form-group">
              <label for="phone">Teléfono</label>
              <input 
                type="tel" 
                id="phone" 
                formControlName="phone" 
                placeholder="Ej: 987654321"
                class="form-control">
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label for="semester">Semestre *</label>
              <select id="semester" formControlName="semester" class="form-control">
                <option value="">Seleccionar semestre</option>
                <option value="1">1er Semestre</option>
                <option value="2">2do Semestre</option>
                <option value="3">3er Semestre</option>
                <option value="4">4to Semestre</option>
                <option value="5">5to Semestre</option>
                <option value="6">6to Semestre</option>
                <option value="7">7mo Semestre</option>
                <option value="8">8vo Semestre</option>
                <option value="9">9no Semestre</option>
                <option value="10">10mo Semestre</option>
              </select>
              <div class="error" *ngIf="studentForm.get('semester')?.invalid && studentForm.get('semester')?.touched">
                El semestre es requerido
              </div>
            </div>
          </div>
        </div>

        <!-- Captura de Fotos -->
        <div class="form-section">
          <h2>📸 Fotos para Reconocimiento Facial</h2>
          <p>Captura o sube al menos 3 fotos del estudiante para un mejor reconocimiento</p>
          
          <!-- Cámara -->
          <div class="camera-section">
            <div class="camera-controls">
              <button type="button" (click)="testCamera()" class="btn btn-info">
                🔍 Probar Cámara
              </button>
              <button type="button" (click)="startCamera()" [disabled]="isStreaming" class="btn btn-primary">
                📹 Iniciar Cámara
              </button>
              <button type="button" (click)="stopCamera()" [disabled]="!isStreaming" class="btn btn-secondary">
                ⏹️ Detener Cámara
              </button>
              <button type="button" (click)="capturePhoto()" [disabled]="!isStreaming || isProcessing" class="btn btn-success">
                📷 Capturar Foto
              </button>
            </div>
            
            <div class="camera-container">
              <video #videoElement autoplay muted class="camera-video" [style.display]="isStreaming ? 'block' : 'none'"></video>
              <canvas #canvasElement style="display: none;"></canvas>
            </div>
          </div>

          <!-- Subir archivos -->
          <div class="upload-section">
            <label for="photoUpload" class="upload-label">
              📁 Subir Fotos
            </label>
            <input 
              type="file" 
              id="photoUpload" 
              #photoUpload
              (change)="onFileSelected($event)"
              accept="image/*"
              multiple
              class="file-input">
          </div>

          <!-- Galería de fotos capturadas -->
          <div class="photos-gallery" *ngIf="capturedPhotos.length > 0">
            <h3>Fotos Capturadas ({{ capturedPhotos.length }}/10)</h3>
            <div class="photos-grid">
              <div class="photo-item" *ngFor="let photo of capturedPhotos; let i = index">
                <img [src]="photo" [alt]="'Foto ' + (i + 1)" class="photo-preview">
                <button type="button" (click)="removePhoto(i)" class="remove-photo">❌</button>
              </div>
            </div>
          </div>
        </div>

        <!-- Botones de acción -->
        <div class="form-actions">
          <button type="button" (click)="goBack()" class="btn btn-secondary">
            ← Volver
          </button>
          <button 
            type="submit" 
            [disabled]="studentForm.invalid || capturedPhotos.length < 3 || isProcessing"
            class="btn btn-primary">
            <span *ngIf="isProcessing">🔄 Procesando...</span>
            <span *ngIf="!isProcessing">✅ Registrar Estudiante</span>
          </button>
        </div>
      </form>
    </div>
  `,
  styles: [`
    .registration-container {
      max-width: 1000px;
      margin: 0 auto;
      padding: 20px;
    }

    .header {
      text-align: center;
      margin-bottom: 30px;
    }

    .header h1 {
      color: #333;
      margin-bottom: 10px;
    }

    .header p {
      color: #666;
      font-size: 16px;
    }

    .registration-form {
      background: white;
      border-radius: 12px;
      padding: 30px;
      box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }

    .form-section {
      margin-bottom: 40px;
      padding-bottom: 30px;
      border-bottom: 1px solid #e9ecef;
    }

    .form-section:last-child {
      border-bottom: none;
    }

    .form-section h2 {
      color: #333;
      margin-bottom: 20px;
      font-size: 20px;
    }

    .form-row {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;
      margin-bottom: 20px;
    }

    .form-group {
      display: flex;
      flex-direction: column;
    }

    .form-group label {
      font-weight: 600;
      margin-bottom: 8px;
      color: #333;
    }

    .form-control {
      padding: 12px;
      border: 2px solid #e9ecef;
      border-radius: 8px;
      font-size: 16px;
      transition: border-color 0.3s;
    }

    .form-control:focus {
      outline: none;
      border-color: #007bff;
    }

    .error {
      color: #dc3545;
      font-size: 14px;
      margin-top: 5px;
    }

    .camera-section {
      margin-bottom: 30px;
    }

    .camera-controls {
      display: flex;
      gap: 10px;
      margin-bottom: 20px;
      flex-wrap: wrap;
    }

    .camera-container {
      text-align: center;
    }

    .camera-video {
      width: 100%;
      max-width: 500px;
      height: 300px;
      object-fit: cover;
      border-radius: 8px;
      border: 2px solid #e9ecef;
    }

    .upload-section {
      margin-bottom: 30px;
    }

    .upload-label {
      display: inline-block;
      padding: 12px 24px;
      background: #f8f9fa;
      border: 2px dashed #007bff;
      border-radius: 8px;
      cursor: pointer;
      transition: all 0.3s;
      text-align: center;
      font-weight: 600;
      color: #007bff;
    }

    .upload-label:hover {
      background: #e3f2fd;
      border-color: #0056b3;
    }

    .file-input {
      display: none;
    }

    .photos-gallery h3 {
      color: #333;
      margin-bottom: 15px;
    }

    .photos-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
      gap: 15px;
    }

    .photo-item {
      position: relative;
      border-radius: 8px;
      overflow: hidden;
      box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }

    .photo-preview {
      width: 100%;
      height: 120px;
      object-fit: cover;
    }

    .remove-photo {
      position: absolute;
      top: 5px;
      right: 5px;
      background: rgba(220, 53, 69, 0.8);
      color: white;
      border: none;
      border-radius: 50%;
      width: 25px;
      height: 25px;
      cursor: pointer;
      font-size: 12px;
    }

    .form-actions {
      display: flex;
      justify-content: space-between;
      margin-top: 30px;
      padding-top: 20px;
      border-top: 1px solid #e9ecef;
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

    .btn:disabled {
      opacity: 0.6;
      cursor: not-allowed;
    }

    .btn-primary {
      background: #007bff;
      color: white;
    }

    .btn-primary:hover:not(:disabled) {
      background: #0056b3;
    }

    .btn-secondary {
      background: #6c757d;
      color: white;
    }

    .btn-secondary:hover:not(:disabled) {
      background: #545b62;
    }

    .btn-success {
      background: #28a745;
      color: white;
    }

    .btn-success:hover:not(:disabled) {
      background: #1e7e34;
    }

    .btn-info {
      background: #17a2b8;
      color: white;
    }

    .btn-info:hover:not(:disabled) {
      background: #138496;
    }

    @media (max-width: 768px) {
      .form-row {
        grid-template-columns: 1fr;
      }
      
      .camera-controls {
        flex-direction: column;
      }
      
      .form-actions {
        flex-direction: column;
        gap: 10px;
      }
    }
  `]
})
export class StudentRegistrationComponent implements OnInit, AfterViewInit {
  @ViewChild('videoElement', { static: false }) videoElement!: ElementRef<HTMLVideoElement>;
  @ViewChild('canvasElement', { static: false }) canvasElement!: ElementRef<HTMLCanvasElement>;
  @ViewChild('photoUpload', { static: false }) photoUpload!: ElementRef<HTMLInputElement>;

  studentForm: FormGroup;
  capturedPhotos: string[] = [];
  isStreaming = false;
  isProcessing = false;
  private stream: MediaStream | null = null;

  constructor(
    private fb: FormBuilder,
    private http: HttpClient,
    private snackBar: MatSnackBar,
    private router: Router
  ) {
    this.studentForm = this.fb.group({
      studentCode: ['', [Validators.required]],
      firstName: ['', [Validators.required]],
      lastName: ['', [Validators.required]],
      email: ['', [Validators.required, Validators.email]],
      phone: [''],
      semester: ['', [Validators.required]],
      career: ['', [Validators.required]]
    });
  }

  ngOnInit() {
    // Inicialización básica
  }

  ngAfterViewInit() {
    // Los ViewChild están disponibles después de que la vista se inicialice
    console.log('AfterViewInit - Video element available:', !!this.videoElement);
    console.log('AfterViewInit - Canvas element available:', !!this.canvasElement);
  }

  testCamera() {
    console.log('Testing camera elements...');
    console.log('Video element:', this.videoElement);
    console.log('Canvas element:', this.canvasElement);
    
    if (this.videoElement) {
      this.snackBar.open('✅ Elemento de video encontrado', 'Cerrar', { duration: 2000 });
    } else {
      this.snackBar.open('❌ Elemento de video no encontrado', 'Cerrar', { duration: 3000 });
    }
    
    if (this.canvasElement) {
      this.snackBar.open('✅ Elemento de canvas encontrado', 'Cerrar', { duration: 2000 });
    } else {
      this.snackBar.open('❌ Elemento de canvas no encontrado', 'Cerrar', { duration: 3000 });
    }
  }

  startCamera() {
    // Verificar que el ViewChild esté disponible
    if (!this.videoElement) {
      this.snackBar.open('❌ Error: Elemento de video no encontrado. Intenta recargar la página.', 'Cerrar', { duration: 5000 });
      return;
    }

    // Verificar si getUserMedia está disponible
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      this.snackBar.open('❌ Error: Cámara no soportada en este navegador', 'Cerrar', { duration: 5000 });
      return;
    }

    navigator.mediaDevices.getUserMedia({
      video: { 
        width: { ideal: 640 },
        height: { ideal: 480 },
        facingMode: 'user'
      }
    }).then(stream => {
      this.stream = stream;
      this.videoElement.nativeElement.srcObject = stream;
      this.isStreaming = true;
      this.snackBar.open('✅ Cámara iniciada', 'Cerrar', { duration: 3000 });
    }).catch(error => {
      console.error('Error accessing camera:', error);
      let errorMessage = 'Error al acceder a la cámara';
      
      if (error.name === 'NotAllowedError') {
        errorMessage = 'Permisos de cámara denegados. Por favor, permite el acceso a la cámara.';
      } else if (error.name === 'NotFoundError') {
        errorMessage = 'No se encontró ninguna cámara en el dispositivo.';
      } else if (error.name === 'NotReadableError') {
        errorMessage = 'La cámara está siendo usada por otra aplicación.';
      }
      
      this.snackBar.open('❌ ' + errorMessage, 'Cerrar', { duration: 5000 });
    });
  }

  stopCamera() {
    if (this.stream) {
      this.stream.getTracks().forEach(track => track.stop());
      this.stream = null;
    }
    this.isStreaming = false;
    
    if (this.videoElement) {
      this.videoElement.nativeElement.srcObject = null;
    }
    
    this.snackBar.open('📹 Cámara detenida', 'Cerrar', { duration: 2000 });
  }

  capturePhoto() {
    if (!this.isStreaming || this.capturedPhotos.length >= 10) return;

    // Verificar que los elementos estén disponibles
    if (!this.canvasElement || !this.videoElement) {
      this.snackBar.open('❌ Error: Elementos de cámara no encontrados', 'Cerrar', { duration: 3000 });
      return;
    }

    const canvas = this.canvasElement.nativeElement;
    const video = this.videoElement.nativeElement;
    const context = canvas.getContext('2d');

    if (context && video.videoWidth > 0 && video.videoHeight > 0) {
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      context.drawImage(video, 0, 0);
      
      const imageData = canvas.toDataURL('image/jpeg', 0.8);
      this.capturedPhotos.push(imageData);
      
      this.snackBar.open(`📷 Foto capturada (${this.capturedPhotos.length}/10)`, 'Cerrar', { duration: 2000 });
    } else {
      this.snackBar.open('❌ Error: Video no está listo para capturar', 'Cerrar', { duration: 3000 });
    }
  }

  onFileSelected(event: any) {
    const files = event.target.files;
    if (files && files.length > 0) {
      for (let i = 0; i < files.length && this.capturedPhotos.length < 10; i++) {
        const file = files[i];
        const reader = new FileReader();
        reader.onload = (e) => {
          if (e.target?.result) {
            this.capturedPhotos.push(e.target.result as string);
          }
        };
        reader.readAsDataURL(file);
      }
      this.snackBar.open(`📁 ${files.length} fotos cargadas`, 'Cerrar', { duration: 3000 });
    }
  }

  removePhoto(index: number) {
    this.capturedPhotos.splice(index, 1);
    this.snackBar.open('🗑️ Foto eliminada', 'Cerrar', { duration: 2000 });
  }

  onSubmit() {
    if (this.studentForm.valid && this.capturedPhotos.length >= 3) {
      this.isProcessing = true;
      
      const studentData: StudentRegistration = {
        ...this.studentForm.value,
        photos: this.capturedPhotos
      };

      this.http.post('http://localhost:5000/register_student', studentData).subscribe({
        next: (response: any) => {
          this.isProcessing = false;
          this.snackBar.open('✅ Estudiante registrado exitosamente', 'Cerrar', { duration: 5000 });
          this.router.navigate(['/students']);
        },
        error: (error) => {
          this.isProcessing = false;
          console.error('Error registering student:', error);
          this.snackBar.open('❌ Error al registrar estudiante: ' + error.message, 'Cerrar', { duration: 5000 });
        }
      });
    }
  }

  goBack() {
    this.router.navigate(['/students']);
  }
}
