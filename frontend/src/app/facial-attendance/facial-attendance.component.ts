import { CommonModule } from '@angular/common';
import { Component, ElementRef, OnInit, ViewChild } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { AttendanceService } from '../services/attendance.service';

@Component({
  selector: 'app-facial-attendance',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatButtonModule,
    MatIconModule,
    MatProgressSpinnerModule,
    MatSnackBarModule
  ],
  template: `
    <div class="facial-attendance-container">
      <h1>Asistencia por Reconocimiento Facial</h1>
      
      <div class="camera-section">
        <mat-card>
          <mat-card-header>
            <mat-card-title>
              <mat-icon>videocam</mat-icon>
              Cámara Web
            </mat-card-title>
          </mat-card-header>
          <mat-card-content>
            <div class="camera-container">
              <video #videoElement 
                     [hidden]="!isStreaming" 
                     autoplay 
                     playsinline
                     class="camera-video">
              </video>
              <canvas #canvasElement 
                      [hidden]="true">
              </canvas>
              
              <div *ngIf="!isStreaming" class="camera-placeholder">
                <mat-icon>videocam_off</mat-icon>
                <p>Cámara no iniciada</p>
              </div>
              
              <div *ngIf="isProcessing" class="processing-overlay">
                <mat-spinner diameter="50"></mat-spinner>
                <p>Procesando imagen...</p>
              </div>
            </div>
            
            <div class="camera-controls">
              <button mat-raised-button 
                      color="primary" 
                      (click)="startCamera()"
                      [disabled]="isStreaming || isProcessing">
                <mat-icon>videocam</mat-icon>
                Iniciar Cámara
              </button>
              
              <button mat-raised-button 
                      color="accent" 
                      (click)="captureAndRecognize()"
                      [disabled]="!isStreaming || isProcessing">
                <mat-icon>camera_alt</mat-icon>
                Tomar Asistencia
              </button>
              
              <button mat-raised-button 
                      color="warn" 
                      (click)="stopCamera()"
                      [disabled]="!isStreaming">
                <mat-icon>stop</mat-icon>
                Detener Cámara
              </button>
            </div>
          </mat-card-content>
        </mat-card>
      </div>
      
      <div class="result-section" *ngIf="lastResult">
        <mat-card>
          <mat-card-header>
            <mat-card-title>
              <mat-icon>person</mat-icon>
              Resultado del Reconocimiento
            </mat-card-title>
          </mat-card-header>
          <mat-card-content>
            <div class="result-content">
              <div class="student-info">
                <h3>{{ lastResult.studentName }}</h3>
                <p><strong>Código:</strong> {{ lastResult.studentCode }}</p>
                <p><strong>Confianza:</strong> {{ (lastResult.confidence * 100).toFixed(1) }}%</p>
              </div>
              
              <div class="emotion-info" *ngIf="lastResult.emotion">
                <h4>Emoción Detectada</h4>
                <p><strong>{{ lastResult.emotion }}</strong></p>
                <p>Confianza: {{ (lastResult.emotionConfidence * 100).toFixed(1) }}%</p>
              </div>
              
              <div class="status-info">
                <mat-icon [class]="lastResult.success ? 'success' : 'error'">
                  {{ lastResult.success ? 'check_circle' : 'error' }}
                </mat-icon>
                <p [class]="lastResult.success ? 'success' : 'error'">
                  {{ lastResult.message }}
                </p>
              </div>
            </div>
          </mat-card-content>
        </mat-card>
      </div>
    </div>
  `,
  styles: [`
    .facial-attendance-container {
      max-width: 800px;
      margin: 0 auto;
    }
    
    h1 {
      color: #1976d2;
      margin-bottom: 30px;
    }
    
    .camera-container {
      position: relative;
      width: 100%;
      max-width: 640px;
      margin: 0 auto;
      background: #f5f5f5;
      border-radius: 8px;
      overflow: hidden;
    }
    
    .camera-video {
      width: 100%;
      height: auto;
      display: block;
    }
    
    .camera-placeholder {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      height: 300px;
      color: #666;
    }
    
    .camera-placeholder mat-icon {
      font-size: 48px;
      width: 48px;
      height: 48px;
      margin-bottom: 10px;
    }
    
    .processing-overlay {
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      background: rgba(0, 0, 0, 0.7);
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      color: white;
    }
    
    .camera-controls {
      display: flex;
      gap: 10px;
      justify-content: center;
      margin-top: 20px;
    }
    
    .result-section {
      margin-top: 30px;
    }
    
    .result-content {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;
    }
    
    .student-info h3 {
      color: #1976d2;
      margin: 0 0 10px 0;
    }
    
    .emotion-info h4 {
      color: #ff9800;
      margin: 0 0 10px 0;
    }
    
    .status-info {
      grid-column: 1 / -1;
      text-align: center;
      padding: 20px;
      background: #f5f5f5;
      border-radius: 8px;
    }
    
    .status-info mat-icon {
      font-size: 48px;
      width: 48px;
      height: 48px;
      margin-bottom: 10px;
    }
    
    .success {
      color: #4caf50;
    }
    
    .error {
      color: #f44336;
    }
    
    @media (max-width: 768px) {
      .result-content {
        grid-template-columns: 1fr;
      }
    }
  `]
})
export class FacialAttendanceComponent implements OnInit {
  @ViewChild('videoElement') videoElement!: ElementRef<HTMLVideoElement>;
  @ViewChild('canvasElement') canvasElement!: ElementRef<HTMLCanvasElement>;

  isStreaming = false;
  isProcessing = false;
  lastResult: any = null;
  private stream: MediaStream | null = null;

  constructor(
    private attendanceService: AttendanceService,
    private snackBar: MatSnackBar
  ) {}

  ngOnInit() {
    // Verificar estado del servicio Python
    this.attendanceService.getPythonServiceStatus().subscribe(
      status => {
        if (!status.available) {
          this.snackBar.open('Servicio de reconocimiento facial no disponible', 'Cerrar', {
            duration: 5000,
            panelClass: ['error-snackbar']
          });
        }
      }
    );
  }

  async startCamera() {
    try {
      this.stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 640, height: 480 }
      });
      
      this.videoElement.nativeElement.srcObject = this.stream;
      this.isStreaming = true;
      
      this.snackBar.open('Cámara iniciada correctamente', 'Cerrar', {
        duration: 3000
      });
    } catch (error) {
      console.error('Error al acceder a la cámara:', error);
      this.snackBar.open('Error al acceder a la cámara', 'Cerrar', {
        duration: 5000,
        panelClass: ['error-snackbar']
      });
    }
  }

  stopCamera() {
    if (this.stream) {
      this.stream.getTracks().forEach(track => track.stop());
      this.stream = null;
    }
    this.isStreaming = false;
    this.videoElement.nativeElement.srcObject = null;
  }

  captureAndRecognize() {
    if (!this.isStreaming) return;

    this.isProcessing = true;
    
    try {
      const canvas = this.canvasElement.nativeElement;
      const video = this.videoElement.nativeElement;
      const context = canvas.getContext('2d');
      
      if (!context) {
        throw new Error('No se pudo obtener el contexto del canvas');
      }
      
      // Configurar canvas con las dimensiones del video
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      
      // Capturar frame del video
      context.drawImage(video, 0, 0, canvas.width, canvas.height);
      
      // Convertir a base64
      const imageBase64 = canvas.toDataURL('image/jpeg', 0.8).split(',')[1];
      
      // Enviar para reconocimiento
      this.attendanceService.takeFacialAttendance({ imageBase64 }).subscribe(
        response => {
          this.lastResult = response;
          this.isProcessing = false;
          
          if (response.success) {
            this.snackBar.open('Asistencia registrada exitosamente', 'Cerrar', {
              duration: 5000,
              panelClass: ['success-snackbar']
            });
          } else {
            this.snackBar.open(response.message || 'Error en el reconocimiento', 'Cerrar', {
              duration: 5000,
              panelClass: ['error-snackbar']
            });
          }
        },
        error => {
          console.error('Error en el reconocimiento:', error);
          this.isProcessing = false;
          this.snackBar.open('Error en el servicio de reconocimiento', 'Cerrar', {
            duration: 5000,
            panelClass: ['error-snackbar']
          });
        }
      );
      
    } catch (error) {
      console.error('Error al capturar imagen:', error);
      this.isProcessing = false;
      this.snackBar.open('Error al capturar imagen', 'Cerrar', {
        duration: 5000,
        panelClass: ['error-snackbar']
      });
    }
  }

  ngOnDestroy() {
    this.stopCamera();
  }
}
