import { CommonModule } from '@angular/common';
import { Component, CUSTOM_ELEMENTS_SCHEMA, ElementRef, OnDestroy, OnInit, ViewChild } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatChipsModule } from '@angular/material/chips';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { MatPaginatorModule } from '@angular/material/paginator';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSelectModule } from '@angular/material/select';
import { MatSlideToggleModule } from '@angular/material/slide-toggle';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { MatTableModule } from '@angular/material/table';
import { MatTabsModule } from '@angular/material/tabs';
import { MatTooltipModule } from '@angular/material/tooltip';
import { Subscription } from 'rxjs';

import {
  CNNEmotionAnalysisRequest,
  CNNEmotionAnalysisResponse,
  CNNEmotionPrediction,
  EmotionChartData
} from '../models/cnn-emotion.model';
import { CNNEmotionService } from '../services/cnn-emotion.service';

/**
 * Componente principal para análisis de emociones CNN-VGG16
 * Adaptado del diseño Streamlit del proyecto /entrenar
 */
@Component({
  selector: 'app-cnn-emotion-analysis',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    MatCardModule,
    MatButtonModule,
    MatIconModule,
    MatProgressSpinnerModule,
    MatSelectModule,
    MatSlideToggleModule,
    MatTabsModule,
    MatTableModule,
    MatPaginatorModule,
    MatSnackBarModule,
    MatProgressBarModule,
    MatChipsModule,
    MatTooltipModule,
    MatFormFieldModule,
    MatInputModule
  ],
  schemas: [CUSTOM_ELEMENTS_SCHEMA],
  template: `
    <div class="cnn-emotion-container">
      <!-- Header -->
      <div class="header-section">
        <div class="header-content">
          <div class="header-icon">🧠</div>
          <div class="header-text">
            <h1>CNN-VGG16 Emotion Analysis</h1>
            <p>Sistema avanzado de reconocimiento de emociones usando Deep Learning</p>
          </div>
        </div>
        <div class="model-status" [class.online]="modelOnline">
          <mat-icon>{{ modelOnline ? 'check_circle' : 'error' }}</mat-icon>
          <span>{{ modelOnline ? 'Modelo Activo' : 'Modelo Inactivo' }}</span>
        </div>
      </div>

      <!-- Tabs principales -->
      <mat-tab-group class="main-tabs" (selectedTabChange)="onTabChange($event)">
        
        <!-- Tab 1: Análisis en Vivo -->
        <mat-tab label="📸 Análisis en Vivo">
          <div class="tab-content">
            <div class="analysis-grid">
              
              <!-- Panel de captura -->
              <mat-card class="capture-panel">
                <mat-card-header>
                  <mat-card-title>
                    <mat-icon>camera_alt</mat-icon>
                    Captura de Imagen
                  </mat-card-title>
                </mat-card-header>
                <mat-card-content>
                  
                  <!-- Área de captura -->
                  <div class="capture-area">
                    <div class="camera-container" *ngIf="!capturedImage">
                      <video #videoElement 
                             [style.display]="cameraActive ? 'block' : 'none'"
                             autoplay playsinline>
                      </video>
                      <div class="camera-placeholder" *ngIf="!cameraActive">
                        <mat-icon>videocam_off</mat-icon>
                        <p>Cámara desactivada</p>
                      </div>
                    </div>
                    
                    <div class="image-preview" *ngIf="capturedImage">
                      <img [src]="capturedImage" alt="Imagen capturada">
                      <button mat-icon-button 
                              class="clear-image-btn"
                              (click)="clearImage()"
                              matTooltip="Limpiar imagen">
                        <mat-icon>close</mat-icon>
                      </button>
                    </div>
                  </div>

                  <!-- Controles de cámara -->
                  <div class="camera-controls">
                    <button mat-raised-button 
                            color="primary"
                            (click)="toggleCamera()"
                            [disabled]="isAnalyzing">
                      <mat-icon>{{ cameraActive ? 'videocam_off' : 'videocam' }}</mat-icon>
                      {{ cameraActive ? 'Desactivar' : 'Activar' }} Cámara
                    </button>
                    
                    <button mat-raised-button 
                            color="accent"
                            (click)="captureFromCamera()"
                            [disabled]="!cameraActive || isAnalyzing">
                      <mat-icon>camera</mat-icon>
                      Capturar
                    </button>
                  </div>

                  <!-- Opciones de captura -->
                  <div class="capture-options">
                    <!-- Subir archivo -->
                    <div class="file-upload">
                      <input #fileInput 
                             type="file" 
                             accept="image/*" 
                             (change)="onFileSelected($event)"
                             style="display: none">
                      <button mat-stroked-button 
                              (click)="fileInput.click()"
                              [disabled]="isAnalyzing">
                        <mat-icon>upload</mat-icon>
                        Subir Imagen
                      </button>
                    </div>

                    <!-- Cámara web -->
                    <div class="camera-controls">
                      <button mat-stroked-button 
                              color="accent"
                              (click)="toggleCamera()"
                              [disabled]="isAnalyzing">
                        <mat-icon>{{ cameraActive ? 'videocam_off' : 'videocam' }}</mat-icon>
                        {{ cameraActive ? 'Detener' : 'Cámara' }}
                      </button>
                      
                      <button mat-raised-button 
                              color="primary"
                              (click)="captureFromCamera()"
                              [disabled]="!cameraActive || isAnalyzing"
                              *ngIf="cameraActive">
                        <mat-icon>camera_alt</mat-icon>
                        Capturar
                      </button>
                    </div>
                  </div>

                  <!-- Vista previa de cámara -->
                  <div class="camera-preview" *ngIf="cameraActive">
                    <video #videoElement 
                           autoplay 
                           playsinline
                           muted
                           [style.width.px]="320"
                           [style.height.px]="240">
                    </video>
                    <canvas #canvasElement 
                            [style.display]="'none'"
                            [width]="320" 
                            [height]="240">
                    </canvas>
                  </div>

                </mat-card-content>
              </mat-card>

              <!-- Panel de configuración -->
              <mat-card class="config-panel">
                <mat-card-header>
                  <mat-card-title>
                    <mat-icon>settings</mat-icon>
                    Configuración
                  </mat-card-title>
                </mat-card-header>
                <mat-card-content>
                  
                  <div class="config-options">
                    <mat-form-field>
                      <mat-label>Tipo de Modelo</mat-label>
                      <mat-select [(value)]="selectedModelType">
                        <mat-option value="custom">CNN Personalizada</mat-option>
                        <mat-option value="vgg16">VGG16 Transfer Learning</mat-option>
                      </mat-select>
                    </mat-form-field>

                    <mat-slide-toggle [(ngModel)]="detectFaces">
                      Detectar rostros automáticamente
                    </mat-slide-toggle>

                    <mat-slide-toggle [(ngModel)]="savePrediction">
                      Guardar predicción en BD
                    </mat-slide-toggle>

                    <mat-slide-toggle [(ngModel)]="realTimeAnalysis"
                                      (change)="toggleRealTimeAnalysis()"
                                      [disabled]="!cameraActive">
                      Análisis en tiempo real
                    </mat-slide-toggle>
                  </div>

                  <!-- Botón de análisis -->
                  <div class="analyze-section">
                    <button mat-raised-button 
                            color="primary"
                            class="analyze-btn"
                            (click)="analyzeEmotion()"
                            [disabled]="!capturedImage || isAnalyzing">
                      <mat-icon *ngIf="!isAnalyzing">psychology</mat-icon>
                      <mat-spinner *ngIf="isAnalyzing" diameter="20"></mat-spinner>
                      {{ isAnalyzing ? 'Analizando...' : 'Analizar Emoción' }}
                    </button>
                  </div>

                </mat-card-content>
              </mat-card>

            </div>

            <!-- Resultados del análisis -->
            <mat-card class="results-panel" *ngIf="lastAnalysisResult">
              <mat-card-header>
                <mat-card-title>
                  <mat-icon>analytics</mat-icon>
                  Resultados del Análisis
                </mat-card-title>
                <mat-card-subtitle>
                  Procesado en {{ lastAnalysisResult.processing_time_ms | number:'1.0-1' }}ms
                </mat-card-subtitle>
              </mat-card-header>
              <mat-card-content>
                
                <div class="results-grid" *ngIf="lastAnalysisResult.success">
                  
                  <!-- Emoción principal -->
                  <div class="main-emotion">
                    <div class="emotion-display" 
                         *ngIf="lastAnalysisResult.predictions.length > 0">
                      <div class="emotion-emoji">
                        {{ lastAnalysisResult.predictions[0].emoji }}
                      </div>
                      <div class="emotion-info">
                        <h3>{{ getEmotionLabel(lastAnalysisResult.predictions[0].predicted_emotion) }}</h3>
                        <div class="confidence-bar">
                          <mat-progress-bar 
                            mode="determinate" 
                            [value]="lastAnalysisResult.predictions[0].confidence * 100"
                            [color]="getConfidenceColor(lastAnalysisResult.predictions[0].confidence)">
                          </mat-progress-bar>
                          <span class="confidence-text">
                            {{ formatConfidence(lastAnalysisResult.predictions[0].confidence) }}
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>

                  <!-- Gráfico de probabilidades -->
                  <div class="probabilities-chart">
                    <h4>Distribución de Probabilidades</h4>
                    <div class="emotion-bars">
                      <div class="emotion-bar-item" *ngFor="let item of probabilitiesChartData">
                        <div class="emotion-bar-label">
                          <span>{{ item.name }}</span>
                          <span class="emotion-bar-value">{{ item.value | number:'1.1-1' }}%</span>
                        </div>
                        <mat-progress-bar 
                          mode="determinate" 
                          [value]="item.value"
                          [color]="getBarColor(item.value)">
                        </mat-progress-bar>
                      </div>
                    </div>
                  </div>

                  <!-- Información técnica -->
                  <div class="technical-info">
                    <h4>Información Técnica</h4>
                    <div class="info-chips">
                      <mat-chip-set>
                        <mat-chip>
                          <mat-icon>face</mat-icon>
                          {{ lastAnalysisResult.faces_detected }} rostro(s)
                        </mat-chip>
                        <mat-chip>
                          <mat-icon>memory</mat-icon>
                          {{ lastAnalysisResult.model_info.type || 'N/A' }}
                        </mat-chip>
                        <mat-chip>
                          <mat-icon>computer</mat-icon>
                          {{ lastAnalysisResult.model_info.device || 'N/A' }}
                        </mat-chip>
                      </mat-chip-set>
                    </div>
                  </div>

                </div>

                <!-- Error -->
                <div class="error-message" *ngIf="!lastAnalysisResult.success">
                  <mat-icon>error</mat-icon>
                  <p>{{ lastAnalysisResult.message }}</p>
                </div>

              </mat-card-content>
            </mat-card>

          </div>
        </mat-tab>

        <!-- Tab 2: Historial -->
        <mat-tab label="📊 Historial">
          <div class="tab-content">
            
            <!-- Filtros -->
            <mat-card class="filters-panel">
              <mat-card-content>
                <div class="filters-row">
                  <mat-form-field>
                    <mat-label>Fecha Inicio</mat-label>
                    <input matInput 
                           type="datetime-local" 
                           [(ngModel)]="filterStartDate">
                  </mat-form-field>
                  
                  <mat-form-field>
                    <mat-label>Fecha Fin</mat-label>
                    <input matInput 
                           type="datetime-local" 
                           [(ngModel)]="filterEndDate">
                  </mat-form-field>
                  
                  <button mat-raised-button 
                          color="primary"
                          (click)="loadPredictions()">
                    <mat-icon>search</mat-icon>
                    Filtrar
                  </button>
                </div>
              </mat-card-content>
            </mat-card>

            <!-- Tabla de predicciones -->
            <mat-card class="predictions-table">
              <mat-card-header>
                <mat-card-title>Historial de Predicciones</mat-card-title>
              </mat-card-header>
              <mat-card-content>
                
                <table mat-table [dataSource]="predictions" class="predictions-mat-table">
                  
                  <ng-container matColumnDef="timestamp">
                    <th mat-header-cell *matHeaderCellDef>Fecha/Hora</th>
                    <td mat-cell *matCellDef="let prediction">
                      {{ prediction.analysis_timestamp | date:'short' }}
                    </td>
                  </ng-container>

                  <ng-container matColumnDef="emotion">
                    <th mat-header-cell *matHeaderCellDef>Emoción</th>
                    <td mat-cell *matCellDef="let prediction">
                      <div class="emotion-cell">
                        <span class="emotion-emoji">{{ getEmotionEmoji(prediction.predicted_emotion) }}</span>
                        <span>{{ getEmotionLabel(prediction.predicted_emotion) }}</span>
                      </div>
                    </td>
                  </ng-container>

                  <ng-container matColumnDef="confidence">
                    <th mat-header-cell *matHeaderCellDef>Confianza</th>
                    <td mat-cell *matCellDef="let prediction">
                      <div class="confidence-cell">
                        <mat-progress-bar 
                          mode="determinate" 
                          [value]="prediction.confidence_score * 100"
                          [color]="getConfidenceColor(prediction.confidence_score)">
                        </mat-progress-bar>
                        <span>{{ formatConfidence(prediction.confidence_score) }}</span>
                      </div>
                    </td>
                  </ng-container>

                  <ng-container matColumnDef="model">
                    <th mat-header-cell *matHeaderCellDef>Modelo</th>
                    <td mat-cell *matCellDef="let prediction">
                      {{ prediction.model_type }}
                    </td>
                  </ng-container>

                  <ng-container matColumnDef="student">
                    <th mat-header-cell *matHeaderCellDef>Estudiante</th>
                    <td mat-cell *matCellDef="let prediction">
                      {{ prediction.student_name || 'N/A' }}
                    </td>
                  </ng-container>

                  <tr mat-header-row *matHeaderRowDef="displayedColumns"></tr>
                  <tr mat-row *matRowDef="let row; columns: displayedColumns;"></tr>
                  
                </table>

                <mat-paginator 
                  [pageSizeOptions]="[10, 25, 50]"
                  showFirstLastButtons>
                </mat-paginator>

              </mat-card-content>
            </mat-card>

          </div>
        </mat-tab>

        <!-- Tab 3: Estadísticas -->
        <mat-tab label="📈 Estadísticas">
          <div class="tab-content">
            
            <!-- Resumen general -->
            <div class="stats-summary">
              <mat-card class="stat-card">
                <mat-card-content>
                  <div class="stat-content">
                    <mat-icon>psychology</mat-icon>
                    <div class="stat-info">
                      <h3>{{ totalPredictions }}</h3>
                      <p>Total Análisis</p>
                    </div>
                  </div>
                </mat-card-content>
              </mat-card>

              <mat-card class="stat-card">
                <mat-card-content>
                  <div class="stat-content">
                    <mat-icon>face</mat-icon>
                    <div class="stat-info">
                      <h3>{{ totalFaces }}</h3>
                      <p>Rostros Detectados</p>
                    </div>
                  </div>
                </mat-card-content>
              </mat-card>

              <mat-card class="stat-card">
                <mat-card-content>
                  <div class="stat-content">
                    <mat-icon>trending_up</mat-icon>
                    <div class="stat-info">
                      <h3>{{ averageConfidence | percent:'1.1-1' }}</h3>
                      <p>Confianza Promedio</p>
                    </div>
                  </div>
                </mat-card-content>
              </mat-card>
            </div>

            <!-- Gráfico de distribución de emociones -->
            <mat-card class="emotion-distribution-chart">
              <mat-card-header>
                <mat-card-title>Distribución de Emociones</mat-card-title>
              </mat-card-header>
              <mat-card-content>
                <div class="emotion-distribution-list">
                  <div class="emotion-dist-item" *ngFor="let item of emotionChartData">
                    <div class="emotion-dist-info">
                      <span class="emotion-emoji">{{ getEmotionEmoji(item.name) }}</span>
                      <span class="emotion-name">{{ item.name }}</span>
                    </div>
                    <div class="emotion-dist-bar">
                      <mat-progress-bar 
                        mode="determinate" 
                        [value]="item.value"
                        [color]="getBarColor(item.value)">
                      </mat-progress-bar>
                      <span class="emotion-dist-value">{{ item.value | number:'1.1-1' }}%</span>
                    </div>
                  </div>
                </div>
              </mat-card-content>
            </mat-card>

          </div>
        </mat-tab>

        <!-- Tab 4: Información -->
        <mat-tab label="ℹ️ Información">
          <div class="tab-content">
            
            <mat-card class="info-panel">
              <mat-card-header>
                <mat-card-title>
                  <mat-icon>info</mat-icon>
                  Acerca del Sistema CNN-VGG16
                </mat-card-title>
              </mat-card-header>
              <mat-card-content>
                
                <div class="info-sections">
                  
                  <div class="info-section">
                    <h3>🧠 Arquitectura del Modelo</h3>
                    <p>
                      Sistema de reconocimiento de emociones basado en redes neuronales convolucionales (CNN) 
                      con soporte para arquitectura personalizada y VGG16 con Transfer Learning.
                    </p>
                    <ul>
                      <li><strong>CNN Personalizada:</strong> 3 capas convolucionales + 2 capas densas</li>
                      <li><strong>VGG16:</strong> Modelo preentrenado adaptado para 7 emociones</li>
                      <li><strong>Entrada:</strong> Imágenes en escala de grises 48x48 píxeles</li>
                      <li><strong>Salida:</strong> Probabilidades para 7 emociones básicas</li>
                    </ul>
                  </div>

                  <div class="info-section">
                    <h3>🎭 Emociones Detectadas</h3>
                    <div class="emotions-grid">
                      <div class="emotion-item" *ngFor="let emotion of supportedEmotions">
                        <span class="emotion-emoji">{{ getEmotionEmoji(emotion) }}</span>
                        <span class="emotion-name">{{ getEmotionLabel(emotion) }}</span>
                      </div>
                    </div>
                  </div>

                  <div class="info-section">
                    <h3>⚙️ Características Técnicas</h3>
                    <ul>
                      <li>Detección automática de rostros con OpenCV</li>
                      <li>Soporte para múltiples rostros en una imagen</li>
                      <li>Análisis en tiempo real desde cámara web</li>
                      <li>Procesamiento optimizado GPU/CPU</li>
                      <li>Almacenamiento de predicciones en base de datos</li>
                      <li>Métricas de confianza y estadísticas detalladas</li>
                    </ul>
                  </div>

                  <div class="info-section">
                    <h3>📊 Dataset de Entrenamiento</h3>
                    <p>
                      Modelo entrenado con el dataset FER-2013 (Facial Expression Recognition 2013):
                    </p>
                    <ul>
                      <li><strong>Total:</strong> 35,887 imágenes</li>
                      <li><strong>Entrenamiento:</strong> 28,709 imágenes</li>
                      <li><strong>Prueba:</strong> 7,178 imágenes</li>
                      <li><strong>Precisión:</strong> ~65% en validación</li>
                    </ul>
                  </div>

                </div>

              </mat-card-content>
            </mat-card>

          </div>
        </mat-tab>

      </mat-tab-group>

    </div>
  `,
  styleUrls: ['./cnn-emotion-analysis.component.scss']
})
export class CNNEmotionAnalysisComponent implements OnInit, OnDestroy {
  @ViewChild('videoElement') videoElement!: ElementRef<HTMLVideoElement>;
  @ViewChild('canvasElement') canvasElement!: ElementRef<HTMLCanvasElement>;
  @ViewChild('fileInput') fileInput!: ElementRef<HTMLInputElement>;

  // Estado de la aplicación
  modelOnline = false;
  cameraActive = false;
  isAnalyzing = false;
  capturedImage: string | null = null;
  
  // Manejo de cámara
  private mediaStream: MediaStream | null = null;

  // Configuración
  selectedModelType: 'custom' | 'vgg16' = 'custom';
  detectFaces = true;
  savePrediction = true;
  realTimeAnalysis = false;
  
  // Análisis en tiempo real
  private realTimeInterval: any = null;
  private readonly REAL_TIME_INTERVAL = 2000; // 2 segundos

  // Resultados
  lastAnalysisResult: CNNEmotionAnalysisResponse | null = null;
  probabilitiesChartData: any[] = [];

  // Historial
  predictions: CNNEmotionPrediction[] = [];
  displayedColumns = ['timestamp', 'emotion', 'confidence', 'model', 'student'];
  filterStartDate: string = '';
  filterEndDate: string = '';

  // Estadísticas
  totalPredictions = 0;
  totalFaces = 0;
  averageConfidence = 0;
  emotionChartData: EmotionChartData[] = [];

  // Configuración de gráficos (ya no se usa ngx-charts)
  getBarColor(value: number): 'primary' | 'accent' | 'warn' {
    if (value >= 70) return 'primary';
    if (value >= 40) return 'accent';
    return 'warn';
  }

  // Emociones soportadas
  supportedEmotions = ['happy', 'sad', 'angry', 'surprise', 'fear', 'disgust', 'neutral'];

  private readonly subscriptions: Subscription[] = [];
  constructor(
    private readonly cnnEmotionService: CNNEmotionService,
    private readonly snackBar: MatSnackBar
  ) {}

  ngOnInit(): void {
    this.checkModelStatus();
    this.loadInitialData();
    this.setupAnalysisStateSubscription();
  }

  ngOnDestroy(): void {
    this.subscriptions.forEach(sub => sub.unsubscribe());
    this.stopCamera();
  }

  private setupAnalysisStateSubscription(): void {
    const sub = this.cnnEmotionService.analysisState$.subscribe(state => {
      this.isAnalyzing = state.isAnalyzing;
      if (state.lastResult) {
        this.lastAnalysisResult = state.lastResult;
        this.updateProbabilitiesChart();
      }
      if (state.error) {
        this.showError(state.error);
      }
    });
    this.subscriptions.push(sub);
  }

  private checkModelStatus(): void {
    const sub = this.cnnEmotionService.healthCheck().subscribe({
      next: (response) => {
        this.modelOnline = response.status === 'healthy';
      },
      error: (error: any) => {
        this.modelOnline = false;
      }
    });
    this.subscriptions.push(sub);
  }

  private loadInitialData(): void {
    this.loadPredictions();
    this.loadStatistics();
  }

  clearImage(): void {
    this.capturedImage = null;
    this.lastAnalysisResult = null;
    this.probabilitiesChartData = [];
  }

  // === ARCHIVO ===

  async onFileSelected(event: any): Promise<void> {
    const file = event.target.files[0];
    if (!file) return;

    if (!this.cnnEmotionService.isValidImageFile(file)) {
      this.showError('Formato de imagen no válido');
      return;
    }

    try {
      // Redimensionar imagen para optimizar procesamiento
      const base64 = await this.cnnEmotionService.resizeImage(file);
      this.capturedImage = `data:image/jpeg;base64,${base64}`;
    } catch (error) {
      console.error('Error procesando imagen:', error);
      this.showError('Error procesando la imagen');
    }
  }

  // === CÁMARA ===

  async toggleCamera(): Promise<void> {
    if (this.cameraActive) {
      this.stopCamera();
    } else {
      await this.startCamera();
    }
  }

  private async startCamera(): Promise<void> {
    try {
      this.mediaStream = await navigator.mediaDevices.getUserMedia({
        video: { 
          width: { ideal: 640 },
          height: { ideal: 480 },
          facingMode: 'user'
        }
      });
      
      if (this.videoElement?.nativeElement) {
        this.videoElement.nativeElement.srcObject = this.mediaStream;
        this.cameraActive = true;
        this.showSuccess('Cámara activada correctamente');
      }
    } catch (error) {
      console.error('Error accediendo a la cámara:', error);
      this.showError('No se pudo acceder a la cámara. Verifica los permisos.');
    }
  }

  private stopCamera(): void {
    // Detener análisis en tiempo real
    if (this.realTimeAnalysis) {
      this.realTimeAnalysis = false;
      this.stopRealTimeAnalysis();
    }

    if (this.mediaStream) {
      this.mediaStream.getTracks().forEach(track => track.stop());
      this.mediaStream = null;
    }
    
    if (this.videoElement?.nativeElement) {
      this.videoElement.nativeElement.srcObject = null;
    }
    
    this.cameraActive = false;
    this.showSuccess('Cámara desactivada');
  }

  captureFromCamera(): void {
    if (!this.cameraActive || !this.videoElement?.nativeElement || !this.canvasElement?.nativeElement) {
      this.showError('Cámara no disponible');
      return;
    }

    const video = this.videoElement.nativeElement;
    const canvas = this.canvasElement.nativeElement;
    const context = canvas.getContext('2d');

    if (!context) {
      this.showError('Error capturando imagen');
      return;
    }

    // Capturar frame del video
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    context.drawImage(video, 0, 0, canvas.width, canvas.height);

    // Convertir a base64
    this.capturedImage = canvas.toDataURL('image/jpeg', 0.8);
    this.showSuccess('Imagen capturada correctamente');
    
    // Opcional: detener cámara después de capturar
    // this.stopCamera();
  }

  toggleRealTimeAnalysis(): void {
    if (this.realTimeAnalysis) {
      this.startRealTimeAnalysis();
    } else {
      this.stopRealTimeAnalysis();
    }
  }

  private startRealTimeAnalysis(): void {
    if (!this.cameraActive) {
      this.showWarning('Activa la cámara primero para análisis en tiempo real');
      this.realTimeAnalysis = false;
      return;
    }

    this.realTimeInterval = setInterval(() => {
      if (this.cameraActive && !this.isAnalyzing) {
        this.captureAndAnalyzeRealTime();
      }
    }, this.REAL_TIME_INTERVAL);

    this.showInfo('Análisis en tiempo real activado');
  }

  private stopRealTimeAnalysis(): void {
    if (this.realTimeInterval) {
      clearInterval(this.realTimeInterval);
      this.realTimeInterval = null;
    }
    this.showInfo('Análisis en tiempo real desactivado');
  }

  private async captureAndAnalyzeRealTime(): Promise<void> {
    if (!this.cameraActive || !this.videoElement?.nativeElement || !this.canvasElement?.nativeElement) {
      return;
    }

    const video = this.videoElement.nativeElement;
    const canvas = this.canvasElement.nativeElement;
    const context = canvas.getContext('2d');

    if (!context) return;

    // Capturar frame silenciosamente
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    context.drawImage(video, 0, 0, canvas.width, canvas.height);

    const imageData = canvas.toDataURL('image/jpeg', 0.6);
    const base64 = imageData.split(',')[1];

    // Análisis silencioso (sin guardar en BD)
    const request: CNNEmotionAnalysisRequest = {
      image_base64: base64,
      model_type: this.selectedModelType,
      detect_faces: this.detectFaces,
      save_prediction: false, // No guardar en tiempo real
      context_type: 'real_time'
    };

    this.cnnEmotionService.analyzeEmotion(request).subscribe({
      next: (response) => {
        if (response.success) {
          // Actualizar solo los gráficos, sin notificaciones
          this.lastAnalysisResult = response;
          this.updateProbabilitiesChart();
        }
      },
      error: (error) => {
        console.warn('Error en análisis tiempo real:', error);
        // No mostrar errores en tiempo real para no molestar al usuario
      }
    });
  }

  // === ANÁLISIS ===

  async analyzeEmotion(): Promise<void> {
    if (!this.capturedImage) return;

    try {
      const base64 = this.capturedImage.split(',')[1];
      
      const request: CNNEmotionAnalysisRequest = {
        image_base64: base64,
        model_type: this.selectedModelType,
        detect_faces: this.detectFaces,
        save_prediction: this.savePrediction,
        context_type: 'analysis'
      };

      const sub = this.cnnEmotionService.analyzeEmotion(request).subscribe({
        next: (response) => {
          if (response.success) {
            this.showSuccess('Análisis completado exitosamente');
            if (this.savePrediction) {
              this.loadPredictions(); // Recargar historial
              this.loadStatistics(); // Recargar estadísticas
            }
          } else {
            this.showError(response.message || 'Error en el análisis');
          }
        },
        error: (error: any) => {
          console.error('Error en análisis:', error);
          this.showError('Error comunicándose con el servidor');
        }
      });
      this.subscriptions.push(sub);

    } catch (error) {
      console.error('Error preparando análisis:', error);
      this.showError('Error preparando el análisis');
    }
  }

  private updateProbabilitiesChart(): void {
    if (!this.lastAnalysisResult?.predictions?.length) return;

    const probabilities = this.lastAnalysisResult.predictions[0].probabilities;
    this.probabilitiesChartData = Object.entries(probabilities)
      .map(([emotion, value]) => ({
        name: this.getEmotionLabel(emotion),
        value: value * 100
      }))
      .sort((a, b) => b.value - a.value); // Ordenar por valor descendente
  }

  // === HISTORIAL ===

  loadPredictions(): void {
    let observable: any;

    if (this.filterStartDate && this.filterEndDate) {
      const startDate = new Date(this.filterStartDate);
      const endDate = new Date(this.filterEndDate);
      observable = this.cnnEmotionService.getPredictionsByDateRange(startDate, endDate);
    } else {
      observable = this.cnnEmotionService.getPredictions(0, 50);
    }

    const sub = observable.subscribe({
      next: (response: any) => {
        this.predictions = Array.isArray(response) ? response : response.content || [];
      },
      error: (error: any) => {
        console.error('Error cargando predicciones:', error);
        this.showError('Error cargando el historial');
      }
    });
    this.subscriptions.push(sub);
  }

  // === ESTADÍSTICAS ===

  loadStatistics(): void {
    const startDate = this.filterStartDate ? new Date(this.filterStartDate) : undefined;
    const endDate = this.filterEndDate ? new Date(this.filterEndDate) : undefined;

    const sub = this.cnnEmotionService.getEmotionStatistics(startDate, endDate).subscribe({
      next: (stats) => {
        this.totalPredictions = stats.total_predictions;
        this.emotionChartData = this.cnnEmotionService.convertToChartData(stats);
        
        // Calcular estadísticas adicionales
        this.calculateAdditionalStats();
      },
      error: (error: any) => {
        console.error('Error cargando estadísticas:', error);
        this.showError('Error cargando las estadísticas');
      }
    });
    this.subscriptions.push(sub);
  }

  private calculateAdditionalStats(): void {
    if (this.predictions.length > 0) {
      this.totalFaces = this.predictions.reduce((sum, p) => sum + (p.faces_detected || 0), 0);
      this.averageConfidence = this.predictions.reduce((sum, p) => sum + p.confidence_score, 0) / this.predictions.length;
    }
  }

  // === EVENTOS ===

  onTabChange(event: any): void {
    const tabIndex = event.index;
    
    switch (tabIndex) {
      case 1: // Historial
        this.loadPredictions();
        break;
      case 2: // Estadísticas
        this.loadStatistics();
        break;
    }
  }

  // === UTILIDADES ===

  getEmotionLabel(emotion: string): string {
    return this.cnnEmotionService.getEmotionLabel(emotion);
  }

  getEmotionEmoji(emotion: string): string {
    return this.cnnEmotionService.getEmotionEmoji(emotion);
  }

  formatConfidence(confidence: number): string {
    return this.cnnEmotionService.formatConfidence(confidence);
  }

  getConfidenceColor(confidence: number): 'primary' | 'accent' | 'warn' {
    if (confidence >= 0.8) return 'primary';
    if (confidence >= 0.6) return 'accent';
    return 'warn';
  }

  // === NOTIFICACIONES ===

  private showSuccess(message: string): void {
    this.snackBar.open(`✅ ${message}`, 'Cerrar', {
      duration: 3000,
      panelClass: ['success-snackbar'],
      horizontalPosition: 'end',
      verticalPosition: 'top'
    });
  }

  private showError(message: string): void {
    this.snackBar.open(`❌ ${message}`, 'Cerrar', {
      duration: 5000,
      panelClass: ['error-snackbar'],
      horizontalPosition: 'end',
      verticalPosition: 'top'
    });
  }

  private showWarning(message: string): void {
    this.snackBar.open(`⚠️ ${message}`, 'Cerrar', {
      duration: 4000,
      panelClass: ['warning-snackbar'],
      horizontalPosition: 'end',
      verticalPosition: 'top'
    });
  }

  private showInfo(message: string): void {
    this.snackBar.open(`ℹ️ ${message}`, 'Cerrar', {
      duration: 3000,
      panelClass: ['info-snackbar'],
      horizontalPosition: 'end',
      verticalPosition: 'top'
    });
  }
}
