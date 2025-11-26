import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable, BehaviorSubject } from 'rxjs';
import { map, catchError } from 'rxjs/operators';
import { 
  CNNEmotionAnalysisRequest, 
  CNNEmotionAnalysisResponse, 
  CNNEmotionPrediction,
  EmotionStatistics,
  EmotionChartData,
  EMOTION_COLORS,
  EMOTION_EMOJIS,
  EMOTION_LABELS
} from '../models/cnn-emotion.model';

/**
 * Servicio para análisis de emociones usando CNN-VGG16
 */
@Injectable({
  providedIn: 'root'
})
export class CNNEmotionService {
  private readonly API_URL = '/api/cnn-emotions';
  
  // Estado del análisis en tiempo real
  private analysisStateSubject = new BehaviorSubject<{
    isAnalyzing: boolean;
    lastResult?: CNNEmotionAnalysisResponse;
    error?: string;
  }>({
    isAnalyzing: false
  });
  
  public analysisState$ = this.analysisStateSubject.asObservable();

  constructor(private http: HttpClient) {}

  /**
   * Analiza emoción en una imagen
   */
  analyzeEmotion(request: CNNEmotionAnalysisRequest): Observable<CNNEmotionAnalysisResponse> {
    this.analysisStateSubject.next({ isAnalyzing: true });
    
    return this.http.post<CNNEmotionAnalysisResponse>(`${this.API_URL}/analyze`, request)
      .pipe(
        map(response => {
          this.analysisStateSubject.next({ 
            isAnalyzing: false, 
            lastResult: response 
          });
          return response;
        }),
        catchError(error => {
          this.analysisStateSubject.next({ 
            isAnalyzing: false, 
            error: error.message || 'Error en análisis' 
          });
          throw error;
        })
      );
  }

  /**
   * Análisis rápido (sin guardar en BD)
   */
  quickAnalyze(imageBase64: string, modelType: 'custom' | 'vgg16' = 'custom'): Observable<CNNEmotionAnalysisResponse> {
    const request = {
      image_base64: imageBase64,
      model_type: modelType,
      detect_faces: true
    };
    
    this.analysisStateSubject.next({ isAnalyzing: true });
    
    return this.http.post<CNNEmotionAnalysisResponse>(`${this.API_URL}/analyze/quick`, request)
      .pipe(
        map(response => {
          this.analysisStateSubject.next({ 
            isAnalyzing: false, 
            lastResult: response 
          });
          return response;
        }),
        catchError(error => {
          this.analysisStateSubject.next({ 
            isAnalyzing: false, 
            error: error.message || 'Error en análisis rápido' 
          });
          throw error;
        })
      );
  }

  /**
   * Obtiene predicciones por estudiante
   */
  getPredictionsByStudent(studentId: string): Observable<CNNEmotionPrediction[]> {
    return this.http.get<CNNEmotionPrediction[]>(`${this.API_URL}/predictions/student/${studentId}`);
  }

  /**
   * Obtiene predicciones por sesión de clase
   */
  getPredictionsBySession(sessionId: string): Observable<CNNEmotionPrediction[]> {
    return this.http.get<CNNEmotionPrediction[]>(`${this.API_URL}/predictions/session/${sessionId}`);
  }

  /**
   * Obtiene predicciones en un rango de fechas
   */
  getPredictionsByDateRange(startDate: Date, endDate: Date): Observable<CNNEmotionPrediction[]> {
    const params = new HttpParams()
      .set('startDate', startDate.toISOString())
      .set('endDate', endDate.toISOString());
    
    return this.http.get<CNNEmotionPrediction[]>(`${this.API_URL}/predictions/date-range`, { params });
  }

  /**
   * Obtiene predicciones con paginación
   */
  getPredictions(page: number = 0, size: number = 20): Observable<{
    content: CNNEmotionPrediction[];
    totalElements: number;
    totalPages: number;
    size: number;
    number: number;
  }> {
    const params = new HttpParams()
      .set('page', page.toString())
      .set('size', size.toString());
    
    return this.http.get<any>(`${this.API_URL}/predictions`, { params });
  }

  /**
   * Obtiene estadísticas de emociones
   */
  getEmotionStatistics(startDate?: Date, endDate?: Date): Observable<EmotionStatistics> {
    let params = new HttpParams();
    
    if (startDate) {
      params = params.set('startDate', startDate.toISOString());
    }
    if (endDate) {
      params = params.set('endDate', endDate.toISOString());
    }
    
    return this.http.get<EmotionStatistics>(`${this.API_URL}/statistics`, { params });
  }

  /**
   * Convierte estadísticas a datos para gráficos
   */
  convertToChartData(statistics: EmotionStatistics): EmotionChartData[] {
    return Object.entries(statistics.emotion_counts).map(([emotion, count]) => ({
      name: EMOTION_LABELS[emotion] || emotion,
      value: count,
      percentage: statistics.emotion_percentages[emotion] || 0,
      emoji: EMOTION_EMOJIS[emotion] || '😐',
      color: EMOTION_COLORS[emotion] || '#607D8B'
    }));
  }

  /**
   * Obtiene información del modelo
   */
  getModelInfo(): Observable<any> {
    return this.http.get(`${this.API_URL}/model-info`);
  }

  /**
   * Health check del servicio
   */
  healthCheck(): Observable<any> {
    return this.http.get(`${this.API_URL}/health`);
  }

  /**
   * Convierte imagen File a base64
   */
  fileToBase64(file: File): Promise<string> {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => {
        const result = reader.result as string;
        // Remover el prefijo data:image/...;base64,
        const base64 = result.split(',')[1];
        resolve(base64);
      };
      reader.onerror = reject;
      reader.readAsDataURL(file);
    });
  }

  /**
   * Convierte canvas a base64
   */
  canvasToBase64(canvas: HTMLCanvasElement): string {
    const dataURL = canvas.toDataURL('image/jpeg', 0.8);
    // Remover el prefijo data:image/...;base64,
    return dataURL.split(',')[1];
  }

  /**
   * Redimensiona imagen manteniendo aspecto
   */
  resizeImage(file: File, maxWidth: number = 800, maxHeight: number = 600): Promise<string> {
    return new Promise((resolve, reject) => {
      const img = new Image();
      const canvas = document.createElement('canvas');
      const ctx = canvas.getContext('2d');

      img.onload = () => {
        // Calcular nuevas dimensiones
        let { width, height } = img;
        
        if (width > height) {
          if (width > maxWidth) {
            height = (height * maxWidth) / width;
            width = maxWidth;
          }
        } else {
          if (height > maxHeight) {
            width = (width * maxHeight) / height;
            height = maxHeight;
          }
        }

        // Redimensionar
        canvas.width = width;
        canvas.height = height;
        ctx?.drawImage(img, 0, 0, width, height);

        // Convertir a base64
        const base64 = this.canvasToBase64(canvas);
        resolve(base64);
      };

      img.onerror = reject;
      img.src = URL.createObjectURL(file);
    });
  }

  /**
   * Valida formato de imagen
   */
  isValidImageFile(file: File): boolean {
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/bmp', 'image/webp'];
    return validTypes.includes(file.type);
  }

  /**
   * Obtiene el color de una emoción
   */
  getEmotionColor(emotion: string): string {
    return EMOTION_COLORS[emotion] || '#607D8B';
  }

  /**
   * Obtiene el emoji de una emoción
   */
  getEmotionEmoji(emotion: string): string {
    return EMOTION_EMOJIS[emotion] || '😐';
  }

  /**
   * Obtiene la etiqueta en español de una emoción
   */
  getEmotionLabel(emotion: string): string {
    return EMOTION_LABELS[emotion] || emotion;
  }

  /**
   * Formatea el porcentaje de confianza
   */
  formatConfidence(confidence: number): string {
    return `${(confidence * 100).toFixed(1)}%`;
  }

  /**
   * Obtiene la clase CSS para el nivel de confianza
   */
  getConfidenceClass(confidence: number): string {
    if (confidence >= 0.8) return 'confidence-high';
    if (confidence >= 0.6) return 'confidence-medium';
    return 'confidence-low';
  }

  /**
   * Resetea el estado del análisis
   */
  resetAnalysisState(): void {
    this.analysisStateSubject.next({ isAnalyzing: false });
  }
}
