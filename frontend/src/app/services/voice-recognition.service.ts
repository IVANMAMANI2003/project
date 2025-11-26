import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';

export interface VoiceAnalysisResult {
  transcription: string;
  voice_emotion_tone: string;
  tone_score: number;
  all_tone_scores: { [key: string]: number };
  combined_emotion: string;
  // Análisis de texto
  text_sentiment?: string;
  text_sentiment_score?: number;
  text_emotion?: string;
  text_emotion_score?: number;
  text_polarity?: number;
  all_text_sentiment_scores?: { [key: string]: number };
}

export interface BotResponse {
  question: string;
  conversation_id?: string;
}

@Injectable({
  providedIn: 'root'
})
export class VoiceRecognitionService {
  private apiUrl = 'http://localhost:5000'; // Python API
  private backendUrl = 'http://localhost:8080/api'; // Spring Boot Backend

  constructor(private http: HttpClient) {}

  /**
   * Analiza audio usando el módulo de voz (STT + SER)
   */
  analyzeVoice(audioBlob: Blob): Observable<VoiceAnalysisResult> {
    return new Observable(observer => {
      const reader = new FileReader();
      reader.onloadend = () => {
        try {
          const result = reader.result as string;
          if (!result) {
            observer.error(new Error('No se pudo leer el audio'));
            return;
          }
          
          // Extraer base64 (remover el prefijo data:audio/webm;base64,)
          const base64Audio = result.includes(',') ? result.split(',')[1] : result;
          
          if (!base64Audio || base64Audio.length === 0) {
            observer.error(new Error('Audio base64 vacío'));
            return;
          }
          
          console.log(`Enviando audio: ${base64Audio.length} caracteres base64`);
          
          // Enviar a Python API para análisis
          this.http.post<VoiceAnalysisResult>(`${this.apiUrl}/analyze_voice`, {
            audio_base64: base64Audio
          }).subscribe({
            next: (result) => {
              console.log('Análisis recibido:', result);
              observer.next(result);
            },
            error: (error) => {
              console.error('Error en análisis:', error);
              if (error.error && error.error.message) {
                observer.error(new Error(error.error.message));
              } else {
                observer.error(error);
              }
            }
          });
        } catch (error) {
          console.error('Error procesando audio:', error);
          observer.error(error);
        }
      };
      
      reader.onerror = (error) => {
        console.error('Error leyendo archivo:', error);
        observer.error(new Error('Error al leer el archivo de audio'));
      };
      
      reader.readAsDataURL(audioBlob);
    });
  }

  /**
   * Genera pregunta del bot usando Ollama
   */
  generateBotQuestion(
    userText: string, 
    userEmotion: string, 
    context?: string,
    textSentiment?: string,
    textEmotion?: string,
    textPolarity?: number
  ): Observable<BotResponse> {
    return this.http.post<BotResponse>(`${this.apiUrl}/generate_question`, {
      user_text: userText,
      user_emotion: userEmotion,
      context: context,
      text_sentiment: textSentiment,
      text_emotion: textEmotion,
      text_polarity: textPolarity
    });
  }

  /**
   * Guarda conversación en el backend
   */
  saveConversation(conversationData: any): Observable<any> {
    return this.http.post(`${this.backendUrl}/conversations/complete`, conversationData);
  }

  /**
   * Obtiene conversaciones del backend
   */
  getConversations(studentId?: string): Observable<any[]> {
    const url = studentId 
      ? `${this.backendUrl}/conversations/student/${studentId}`
      : `${this.backendUrl}/conversations`;
    console.log('🔍 Llamando a:', url);
    return this.http.get<any[]>(url);
  }
}
