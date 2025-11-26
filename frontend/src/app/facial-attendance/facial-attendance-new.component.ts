import { CommonModule } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { Component, ElementRef, OnInit, ViewChild } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';

@Component({
  selector: 'app-facial-attendance-new',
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
      <h1>🎥 Asistencia por Reconocimiento Facial</h1>
      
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
              <canvas #canvasElement [hidden]="true"></canvas>
              
              <div *ngIf="!isStreaming" class="camera-placeholder">
                <mat-icon>videocam_off</mat-icon>
                <p>Cámara no iniciada</p>
              </div>
              
              <div *ngIf="isProcessing" class="processing-overlay">
                <mat-spinner diameter="50"></mat-spinner>
                <p>Procesando...</p>
              </div>
            </div>
            
            <div class="camera-controls">
              <button mat-raised-button 
                      color="primary" 
                      (click)="startCamera()"
                      [disabled]="isStreaming">
                <mat-icon>videocam</mat-icon>
                Iniciar Cámara
              </button>
              
              <button mat-raised-button 
                      color="warn" 
                      (click)="stopCamera()"
                      [disabled]="!isStreaming">
                <mat-icon>videocam_off</mat-icon>
                Detener Cámara
              </button>
              
              <button mat-raised-button 
                      color="accent" 
                      (click)="captureAndRecognize()"
                      [disabled]="!isStreaming || isProcessing">
                <mat-icon>face</mat-icon>
                Reconocer Rostro
              </button>
            </div>
          </mat-card-content>
        </mat-card>
      </div>

      <div class="result-section" *ngIf="lastResult">
        <mat-card>
          <mat-card-header>
            <mat-card-title>
              <mat-icon>info</mat-icon>
              Resultado del Reconocimiento
            </mat-card-title>
          </mat-card-header>
          <mat-card-content>
            <div class="result-content">
              <div class="student-info" *ngIf="lastResult.student_found">
                <h3>👤 Estudiante Reconocido</h3>
                <p><strong>Nombre:</strong> {{ lastResult.student_name }}</p>
                <p><strong>Código:</strong> {{ lastResult.student_code }}</p>
                <p><strong>Confianza:</strong> {{ (lastResult.confidence * 100).toFixed(1) }}%</p>
              </div>
              
              <div class="emotion-info">
                <h3>😊 Emoción Detectada</h3>
                <p><strong>Emoción:</strong> {{ lastResult.emotion }}</p>
                <p><strong>Confianza:</strong> {{ (lastResult.emotion_confidence * 100).toFixed(1) }}%</p>
              </div>
              
              <div class="status-info">
                <mat-icon [class]="lastResult.student_found ? 'success' : 'error'">
                  {{ lastResult.student_found ? 'check_circle' : 'error' }}
                </mat-icon>
                <h4>{{ lastResult.student_found ? 'Asistencia Registrada' : 'No se reconoció al estudiante' }}</h4>
                <p>{{ lastResult.message || 'Procesamiento completado' }}</p>
              </div>
            </div>
          </mat-card-content>
        </mat-card>
      </div>

      <div class="status-section">
        <mat-card>
          <mat-card-header>
            <mat-card-title>
              <mat-icon>settings</mat-icon>
              Estado del Sistema
            </mat-card-title>
          </mat-card-header>
          <mat-card-content>
            <div class="status-grid">
              <div class="status-item">
                <mat-icon [class]="pythonApiStatus ? 'success' : 'error'">
                  {{ pythonApiStatus ? 'check_circle' : 'error' }}
                </mat-icon>
                <span>API Python</span>
              </div>
              <div class="status-item">
                <mat-icon [class]="backendStatus ? 'success' : 'error'">
                  {{ backendStatus ? 'check_circle' : 'error' }}
                </mat-icon>
                <span>Backend Spring Boot</span>
              </div>
              <div class="status-item">
                <mat-icon [class]="isStreaming ? 'success' : 'error'">
                  {{ isStreaming ? 'check_circle' : 'error' }}
                </mat-icon>
                <span>Cámara</span>
              </div>
            </div>
          </mat-card-content>
        </mat-card>
      </div>
    </div>
  `,
  styles: [`
    .facial-attendance-container {
      padding: 20px;
      max-width: 1200px;
      margin: 0 auto;
    }
    
    h1 {
      text-align: center;
      color: #333;
      margin-bottom: 30px;
    }
    
    .camera-section, .result-section, .status-section {
      margin-bottom: 30px;
    }
    
    .camera-container {
      position: relative;
      background: #f5f5f5;
      border-radius: 8px;
      overflow: hidden;
      margin-bottom: 20px;
    }
    
    .camera-video {
      width: 100%;
      max-width: 640px;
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
    
    .processing-overlay mat-spinner {
      margin-bottom: 10px;
    }
    
    .camera-controls {
      display: flex;
      gap: 10px;
      justify-content: center;
      flex-wrap: wrap;
    }
    
    .result-content {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;
    }
    
    .student-info, .emotion-info {
      padding: 15px;
      background: #f8f9fa;
      border-radius: 8px;
      border-left: 4px solid #007bff;
    }
    
    .emotion-info {
      border-left-color: #ff9800;
    }
    
    .student-info h3, .emotion-info h3 {
      margin: 0 0 10px 0;
      color: #333;
    }
    
    .student-info p, .emotion-info p {
      margin: 5px 0;
      color: #666;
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
    
    .status-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 15px;
    }
    
    .status-item {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 10px;
      background: #f8f9fa;
      border-radius: 8px;
    }
    
    .status-item mat-icon {
      font-size: 24px;
      width: 24px;
      height: 24px;
    }
    
    @media (max-width: 768px) {
      .result-content {
        grid-template-columns: 1fr;
      }
      
      .camera-controls {
        flex-direction: column;
        align-items: center;
      }
      
      .camera-controls button {
        width: 100%;
        max-width: 300px;
      }
    }
  `]
})
export class FacialAttendanceNewComponent implements OnInit {
  @ViewChild('videoElement') videoElement!: ElementRef<HTMLVideoElement>;
  @ViewChild('canvasElement') canvasElement!: ElementRef<HTMLCanvasElement>;

  isStreaming = false;
  isProcessing = false;
  lastResult: any = null;
  pythonApiStatus = false;
  backendStatus = false;
  private stream: MediaStream | null = null;

  constructor(
    private http: HttpClient,
    private snackBar: MatSnackBar
  ) {}

  ngOnInit() {
    this.checkSystemStatus();
  }

  checkSystemStatus() {
    // Verificar API Python
    this.http.get('http://localhost:5000/health').subscribe({
      next: () => this.pythonApiStatus = true,
      error: () => this.pythonApiStatus = false
    });

    // Verificar Backend Spring Boot
    this.http.get('http://localhost:8080/api/actuator/health').subscribe({
      next: () => this.backendStatus = true,
      error: () => this.backendStatus = false
    });
  }

  async startCamera() {
    try {
      this.stream = await navigator.mediaDevices.getUserMedia({
        video: { 
          width: { ideal: 640 },
          height: { ideal: 480 },
          facingMode: 'user'
        }
      });
      
      this.videoElement.nativeElement.srcObject = this.stream;
      this.isStreaming = true;
      
      this.snackBar.open('✅ Cámara iniciada correctamente', 'Cerrar', {
        duration: 3000
      });
    } catch (error: any) {
      console.error('Error al acceder a la cámara:', error);
      this.snackBar.open('❌ Error al acceder a la cámara: ' + error.message, 'Cerrar', {
        duration: 5000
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
    this.snackBar.open('📹 Cámara detenida', 'Cerrar', { duration: 2000 });
  }

  captureAndRecognize() {
    if (!this.isStreaming || this.isProcessing) return;

    this.isProcessing = true;
    
    try {
      const canvas = this.canvasElement.nativeElement;
      const video = this.videoElement.nativeElement;
      const context = canvas.getContext('2d');
      
      // Verificar que el video esté listo
      if (video.videoWidth === 0 || video.videoHeight === 0) {
        this.snackBar.open('⚠️ Espera a que la cámara esté lista', 'Cerrar', {
          duration: 3000
        });
        this.isProcessing = false;
        return;
      }
      
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      
      if (context) {
        context.drawImage(video, 0, 0);
        const imageData = canvas.toDataURL('image/jpeg', 0.8);
        
        // Verificar que la imagen no esté vacía
        if (!imageData || imageData.length < 1000) {
          this.snackBar.open('❌ Error capturando imagen, intenta de nuevo', 'Cerrar', {
            duration: 3000
          });
          this.isProcessing = false;
          return;
        }
        
        // Preparar datos para enviar a la API Python
        const requestData = {
          image_base64: imageData.split(',')[1], // Remover el prefijo data:image/jpeg;base64,
          session_id: 'attendance_session_' + Date.now(),
          course_code: 'TEST001',
          instructor: 'Profesor Test'
        };
        
        this.http.post('http://localhost:5000/recognize_face', requestData).subscribe({
          next: (result: any) => {
            this.lastResult = result;
            this.isProcessing = false;
            
            if (result.student_found) {
              this.snackBar.open(`✅ Asistencia registrada: ${result.student_name}`, 'Cerrar', {
                duration: 5000
              });
            } else {
              this.snackBar.open('❌ No se reconoció ningún estudiante', 'Cerrar', {
                duration: 3000
              });
            }
          },
          error: (error) => {
            console.error('Error en reconocimiento:', error);
            this.isProcessing = false;
            this.snackBar.open('❌ Error en el reconocimiento facial: ' + error.message, 'Cerrar', {
              duration: 5000
            });
          }
        });
      }
    } catch (error: any) {
      console.error('Error capturando imagen:', error);
      this.isProcessing = false;
      this.snackBar.open('❌ Error capturando imagen: ' + error.message, 'Cerrar', {
        duration: 3000
      });
    }
  }
}
