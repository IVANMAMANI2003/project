import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';

export interface FacialEmotionDetection {
  id?: string;
  emotion: string;
  confidence: number;
  all_emotions: { [key: string]: number };
  face_location?: [number, number, number, number];
  image_path?: string;
  detection_time?: string;
}

export interface FacialEmotionRecord {
  id: string;
  student_id?: string;
  student_name?: string;
  emotion_detected: string;
  confidence_score: number;
  all_emotions: { [key: string]: number };
  face_location?: [number, number, number, number];
  image_path?: string;
  image_base64?: string;
  detection_time?: string;
  notes?: string;
  created_at?: string;
}

@Injectable({
  providedIn: 'root'
})
export class FacialEmotionService {
  private apiUrl = 'http://localhost:8080/api'; // Spring Boot Backend URL

  constructor(private http: HttpClient) {}

  /**
   * Detecta emociones faciales en una imagen
   */
  detectEmotions(imageBase64: string, studentId?: string, notes?: string): Observable<{
    success: boolean;
    message: string;
    data: FacialEmotionDetection;
  }> {
    return this.http.post<{
      success: boolean;
      message: string;
      data: FacialEmotionDetection;
    }>(`${this.apiUrl}/facial-emotions/detect`, {
      image_base64: imageBase64,
      student_id: studentId,
      notes: notes
    });
  }

  /**
   * Obtiene el historial de emociones faciales
   */
  getEmotions(studentId?: string, limit: number = 100, offset: number = 0): Observable<FacialEmotionRecord[]> {
    let url = `${this.apiUrl}/facial-emotions?limit=${limit}&offset=${offset}`;
    if (studentId) {
      url += `&studentId=${studentId}`;
    }
    return this.http.get<FacialEmotionRecord[]>(url);
  }

  /**
   * Obtiene una emoción facial por ID
   */
  getEmotionById(emotionId: string): Observable<FacialEmotionRecord> {
    return this.http.get<FacialEmotionRecord>(`${this.apiUrl}/facial-emotions/${emotionId}`);
  }
}

