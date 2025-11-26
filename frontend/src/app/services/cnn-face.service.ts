import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';

export interface CnnEmotionDetection {
  id?: string;
  emotion: string;
  confidence: number;
  all_emotions: { [key: string]: number };
  face_box?: { x: number; y: number; w: number; h: number };
  image_path?: string;
  detection_time?: string;
}

export interface CnnEmotionRecord {
  id: string;
  student_id?: string;
  student_name?: string;
  emotion_detected: string;
  confidence_score: number;
  all_emotions: { [key: string]: number };
  face_box?: { x: number; y: number; w: number; h: number };
  image_path?: string;
  image_base64?: string;
  model_version?: string;
  detection_time?: string;
  notes?: string;
  created_at?: string;
}

@Injectable({
  providedIn: 'root'
})
export class CnnFaceService {
  private apiUrl = 'http://localhost:8080/api'; // Spring Boot Backend URL

  constructor(private http: HttpClient) {}

  /**
   * Detecta emociones faciales usando el modelo CNN ResNet50
   */
  detectEmotions(imageBase64: string, studentId?: string, notes?: string): Observable<{
    success: boolean;
    message: string;
    data: CnnEmotionDetection;
  }> {
    return this.http.post<{
      success: boolean;
      message: string;
      data: CnnEmotionDetection;
    }>(`${this.apiUrl}/cnn-face/detect`, {
      image_base64: imageBase64,
      student_id: studentId,
      notes: notes
    });
  }

  /**
   * Obtiene el historial de emociones detectadas con CNN
   */
  getEmotions(studentId?: string, limit: number = 100, offset: number = 0): Observable<CnnEmotionRecord[]> {
    let url = `${this.apiUrl}/cnn-face?limit=${limit}&offset=${offset}`;
    if (studentId) {
      url += `&studentId=${studentId}`;
    }
    return this.http.get<CnnEmotionRecord[]>(url);
  }

  /**
   * Obtiene una emoción por ID
   */
  getEmotionById(emotionId: string): Observable<CnnEmotionRecord> {
    return this.http.get<CnnEmotionRecord>(`${this.apiUrl}/cnn-face/${emotionId}`);
  }
}

