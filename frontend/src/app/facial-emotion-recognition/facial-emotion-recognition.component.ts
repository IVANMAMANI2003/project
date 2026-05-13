import { CommonModule } from '@angular/common';
import { Component, ElementRef, OnInit, ViewChild } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { MatTableModule } from '@angular/material/table';
import { MatTabsModule } from '@angular/material/tabs';
import { MatTooltipModule } from '@angular/material/tooltip';
import { FacialEmotionRecord, FacialEmotionService } from '../services/facial-emotion.service';

@Component({
  selector: 'app-facial-emotion-recognition',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatButtonModule,
    MatIconModule,
    MatProgressSpinnerModule,
    MatSnackBarModule,
    MatTabsModule,
    MatTableModule,
    MatTooltipModule
  ],
  template: `
    <div class="facial-emotion-container">
      <h1>😊 Reconocimiento de Emociones Faciales (Random Forest + HOG)</h1>
      
      <mat-tab-group>
        <mat-tab label="Detección">
          <div class="detection-section">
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
                    <p>Procesando emoción...</p>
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
                          (click)="captureAndDetect()"
                          [disabled]="!isStreaming || isProcessing">
                    <mat-icon>sentiment_satisfied</mat-icon>
                    Detectar Emoción
                  </button>
                </div>
              </mat-card-content>
            </mat-card>

            <mat-card *ngIf="lastDetection" class="result-card">
              <mat-card-header>
                <mat-card-title>
                  <mat-icon>emoji_emotions</mat-icon>
                  Resultado de la Detección
                </mat-card-title>
              </mat-card-header>
              <mat-card-content>
                <div class="result-content">
                  <div class="emotion-display">
                    <h2>Emoción Detectada: <span class="emotion-name">{{ lastDetection.emotion }}</span></h2>
                    <p class="confidence">Confianza: {{ (lastDetection.confidence * 100).toFixed(1) }}%</p>
                  </div>
                  
                  <div class="all-emotions" *ngIf="lastDetection.all_emotions">
                    <h3>Todas las Emociones:</h3>
                    <div class="emotion-bars">
                      <div *ngFor="let emotion of getEmotionEntries(lastDetection.all_emotions)" 
                           class="emotion-bar">
                        <span class="emotion-label">{{ emotion[0] }}</span>
                        <div class="bar-container">
                          <div class="bar-fill" [style.width.%]="emotion[1] * 100"></div>
                        </div>
                        <span class="emotion-value">{{ (emotion[1] * 100).toFixed(1) }}%</span>
                      </div>
                    </div>
                  </div>
                  
                  <div class="detection-info">
                    <p><strong>Fecha:</strong> {{ lastDetection.detection_time | date:'medium' }}</p>
                    <p *ngIf="lastDetection.id"><strong>ID Registro:</strong> {{ lastDetection.id }}</p>
                  </div>
                </div>
              </mat-card-content>
            </mat-card>
          </div>
        </mat-tab>

        <mat-tab label="Historial">
          <div class="history-section">
            <mat-card>
              <mat-card-header>
                <mat-card-title>
                  <mat-icon>history</mat-icon>
                  Historial de Emociones
                </mat-card-title>
              </mat-card-header>
              <mat-card-content>
                <div class="history-controls">
                  <button mat-raised-button 
                          color="primary" 
                          (click)="loadHistory()"
                          [disabled]="isLoadingHistory">
                    <mat-icon>refresh</mat-icon>
                    Actualizar
                  </button>
                </div>
                
                <div *ngIf="isLoadingHistory" class="loading">
                  <mat-spinner diameter="40"></mat-spinner>
                  <p>Cargando historial...</p>
                </div>
                
                <div *ngIf="!isLoadingHistory && emotionHistory.length === 0" class="no-data">
                  <mat-icon>inbox</mat-icon>
                  <p>No hay registros de emociones</p>
                </div>
                
                <table mat-table [dataSource]="emotionHistory" *ngIf="!isLoadingHistory && emotionHistory.length > 0" class="emotion-table">
                  <ng-container matColumnDef="detection_time">
                    <th mat-header-cell *matHeaderCellDef>Fecha</th>
                    <td mat-cell *matCellDef="let record">{{ record.detection_time | date:'short' }}</td>
                  </ng-container>
                  
                  <ng-container matColumnDef="student_name">
                    <th mat-header-cell *matHeaderCellDef>Estudiante</th>
                    <td mat-cell *matCellDef="let record">{{ record.student_name || 'Desconocido' }}</td>
                  </ng-container>
                  
                  <ng-container matColumnDef="emotion_detected">
                    <th mat-header-cell *matHeaderCellDef>Emoción</th>
                    <td mat-cell *matCellDef="let record">
                      <span class="emotion-badge">{{ record.emotion_detected }}</span>
                    </td>
                  </ng-container>
                  
                  <ng-container matColumnDef="confidence_score">
                    <th mat-header-cell *matHeaderCellDef>Confianza</th>
                    <td mat-cell *matCellDef="let record">{{ (record.confidence_score * 100).toFixed(1) }}%</td>
                  </ng-container>
                  
                  <ng-container matColumnDef="actions">
                    <th mat-header-cell *matHeaderCellDef>Acciones</th>
                    <td mat-cell *matCellDef="let record">
                      <button mat-icon-button 
                              color="primary" 
                              (click)="viewDetails(record)"
                              matTooltip="Ver detalles">
                        <mat-icon>visibility</mat-icon>
                      </button>
                    </td>
                  </ng-container>
                  
                  <tr mat-header-row *matHeaderRowDef="displayedColumns"></tr>
                  <tr mat-row *matRowDef="let row; columns: displayedColumns;"></tr>
                </table>
              </mat-card-content>
            </mat-card>
          </div>
        </mat-tab>
      </mat-tab-group>
    </div>
  `,
  styles: [`
    .facial-emotion-container {
      padding: 20px;
      max-width: 1200px;
      margin: 0 auto;
    }
    
    h1 {
      text-align: center;
      margin-bottom: 30px;
      color: #1976d2;
    }
    
    .camera-container {
      position: relative;
      width: 100%;
      max-width: 640px;
      margin: 0 auto;
      background: #000;
      border-radius: 8px;
      overflow: hidden;
    }
    
    .camera-video {
      width: 100%;
      height: auto;
      display: block;
    }
    
    .camera-placeholder {
      padding: 60px;
      text-align: center;
      color: #999;
    }
    
    .camera-placeholder mat-icon {
      font-size: 64px;
      width: 64px;
      height: 64px;
      margin-bottom: 16px;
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
    
    .result-card {
      margin-top: 20px;
    }
    
    .result-content {
      padding: 20px;
    }
    
    .emotion-display {
      text-align: center;
      margin-bottom: 30px;
    }
    
    .emotion-name {
      color: #1976d2;
      font-size: 1.5em;
      text-transform: capitalize;
    }
    
    .confidence {
      font-size: 1.2em;
      color: #666;
    }
    
    .all-emotions {
      margin-top: 30px;
    }
    
    .emotion-bars {
      margin-top: 15px;
    }
    
    .emotion-bar {
      display: flex;
      align-items: center;
      margin-bottom: 10px;
      gap: 10px;
    }
    
    .emotion-label {
      min-width: 100px;
      text-transform: capitalize;
      font-weight: 500;
    }
    
    .bar-container {
      flex: 1;
      height: 24px;
      background: #e0e0e0;
      border-radius: 12px;
      overflow: hidden;
    }
    
    .bar-fill {
      height: 100%;
      background: linear-gradient(90deg, #1976d2, #42a5f5);
      transition: width 0.3s ease;
    }
    
    .emotion-value {
      min-width: 50px;
      text-align: right;
      font-size: 0.9em;
      color: #666;
    }
    
    .detection-info {
      margin-top: 20px;
      padding-top: 20px;
      border-top: 1px solid #e0e0e0;
    }
    
    .history-controls {
      margin-bottom: 20px;
    }
    
    .loading, .no-data {
      text-align: center;
      padding: 40px;
      color: #999;
    }
    
    .no-data mat-icon {
      font-size: 64px;
      width: 64px;
      height: 64px;
      margin-bottom: 16px;
    }
    
    .emotion-table {
      width: 100%;
    }
    
    .emotion-badge {
      padding: 4px 12px;
      background: #e3f2fd;
      color: #1976d2;
      border-radius: 12px;
      text-transform: capitalize;
      font-weight: 500;
    }
    
    mat-card {
      margin-bottom: 20px;
    }
  `]
})
export class FacialEmotionRecognitionComponent implements OnInit {
  @ViewChild('videoElement') videoElement!: ElementRef<HTMLVideoElement>;
  @ViewChild('canvasElement') canvasElement!: ElementRef<HTMLCanvasElement>;
  
  isStreaming = false;
  isProcessing = false;
  isLoadingHistory = false;
  lastDetection: any = null;
  emotionHistory: FacialEmotionRecord[] = [];
  
  displayedColumns: string[] = ['detection_time', 'student_name', 'emotion_detected', 'confidence_score', 'actions'];
  
  private stream: MediaStream | null = null;
  
  constructor(
    private facialEmotionService: FacialEmotionService,
    private snackBar: MatSnackBar
  ) {}
  
  ngOnInit(): void {
    this.loadHistory();
  }
  
  startCamera(): void {
    navigator.mediaDevices.getUserMedia({ video: true })
      .then(stream => {
        this.stream = stream;
        this.videoElement.nativeElement.srcObject = stream;
        this.isStreaming = true;
      })
      .catch(error => {
        console.error('Error accessing camera:', error);
        this.snackBar.open('Error al acceder a la cámara', 'Cerrar', { duration: 3000 });
      });
  }
  
  stopCamera(): void {
    if (this.stream) {
      this.stream.getTracks().forEach(track => track.stop());
      this.stream = null;
      this.videoElement.nativeElement.srcObject = null;
      this.isStreaming = false;
    }
  }
  
  captureAndDetect(): void {
    if (!this.isStreaming) {
      return;
    }
    
    this.isProcessing = true;
    
    const video = this.videoElement.nativeElement;
    const canvas = this.canvasElement.nativeElement;
    const context = canvas.getContext('2d');
    
    if (!context) {
      this.isProcessing = false;
      return;
    }
    
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    context.drawImage(video, 0, 0);
    
    const imageBase64 = canvas.toDataURL('image/jpeg', 0.8);
    
    this.facialEmotionService.detectEmotions(imageBase64).subscribe({
      next: (response) => {
        if (response.success && response.data) {
          this.lastDetection = response.data;
          this.snackBar.open('Emoción detectada exitosamente', 'Cerrar', { duration: 3000 });
          this.loadHistory(); // Actualizar historial
        } else {
          this.snackBar.open(response.message || 'Error al detectar emoción', 'Cerrar', { duration: 3000 });
        }
        this.isProcessing = false;
      },
      error: (error) => {
        console.error('Error detecting emotion:', error);
        let errorMessage = 'Error al detectar emoción';
        if (error.error && error.error.message) {
          errorMessage = error.error.message;
        } else if (error.message) {
          errorMessage = error.message;
        }
        this.snackBar.open(errorMessage, 'Cerrar', { duration: 5000 });
        this.isProcessing = false;
      }
    });
  }
  
  loadHistory(): void {
    this.isLoadingHistory = true;
    this.facialEmotionService.getEmotions().subscribe({
      next: (emotions) => {
        this.emotionHistory = emotions;
        this.isLoadingHistory = false;
      },
      error: (error) => {
        console.error('Error loading history:', error);
        this.snackBar.open('Error al cargar historial', 'Cerrar', { duration: 3000 });
        this.isLoadingHistory = false;
      }
    });
  }
  
  viewDetails(record: FacialEmotionRecord): void {
    // Aquí puedes implementar un diálogo o navegación a detalles
    this.snackBar.open(`Emoción: ${record.emotion_detected} (${(record.confidence_score * 100).toFixed(1)}%)`, 'Cerrar', { duration: 3000 });
  }
  
  getEmotionEntries(emotions: { [key: string]: number }): [string, number][] {
    return Object.entries(emotions).sort((a, b) => b[1] - a[1]);
  }
  
  ngOnDestroy(): void {
    this.stopCamera();
  }
}

