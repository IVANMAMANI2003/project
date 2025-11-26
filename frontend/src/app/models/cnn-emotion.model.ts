/**
 * Modelos para análisis de emociones CNN-VGG16
 */

export interface CNNEmotionAnalysisRequest {
  image_base64: string;
  student_id?: string;
  class_session_id?: string;
  model_type?: 'custom' | 'vgg16';
  detect_faces?: boolean;
  context_type?: 'attendance' | 'monitoring' | 'analysis' | 'real_time';
  save_prediction?: boolean;
  save_image?: boolean;
  session_context?: string;
}

export interface CNNEmotionAnalysisResponse {
  success: boolean;
  message?: string;
  faces_detected: number;
  predictions: EmotionPredictionResult[];
  model_info: ModelInfo;
  processing_time_ms: number;
  prediction_id?: string;
}

export interface EmotionPredictionResult {
  face_id: number;
  predicted_emotion: string;
  confidence: number;
  emoji: string;
  bbox?: BoundingBox;
  probabilities: { [emotion: string]: number };
}

export interface BoundingBox {
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface ModelInfo {
  type: string;
  device: string;
  emotions: string[];
  version?: string;
}

export interface CNNEmotionPrediction {
  id: string;
  student_id?: string;
  class_session_id?: string;
  image_path?: string;
  image_base64?: string;
  image_width?: number;
  image_height?: number;
  model_type: string;
  model_version?: string;
  device_used: string;
  faces_detected: number;
  face_bbox_x?: number;
  face_bbox_y?: number;
  face_bbox_width?: number;
  face_bbox_height?: number;
  predicted_emotion: string;
  confidence_score: number;
  emotion_emoji?: string;
  all_probabilities?: string;
  prob_angry?: number;
  prob_disgust?: number;
  prob_fear?: number;
  prob_happy?: number;
  prob_neutral?: number;
  prob_sad?: number;
  prob_surprise?: number;
  processing_time_ms?: number;
  analysis_timestamp: string;
  is_verified?: boolean;
  verification_notes?: string;
  context_type?: string;
  session_context?: string;
  created_at: string;
  updated_at?: string;
  student_name?: string;
  student_code?: string;
  probabilities_map?: { [emotion: string]: number };
}

export interface EmotionStatistics {
  emotion_counts: { [emotion: string]: number };
  emotion_percentages: { [emotion: string]: number };
  total_predictions: number;
}

export interface EmotionChartData {
  name: string;
  value: number;
  percentage: number;
  emoji: string;
  color: string;
}

export const EMOTION_COLORS: { [emotion: string]: string } = {
  happy: '#4CAF50',      // Verde
  sad: '#2196F3',        // Azul
  angry: '#F44336',      // Rojo
  surprise: '#FF9800',   // Naranja
  fear: '#9C27B0',       // Púrpura
  disgust: '#795548',    // Marrón
  neutral: '#607D8B'     // Gris azulado
};

export const EMOTION_EMOJIS: { [emotion: string]: string } = {
  happy: '😊',
  sad: '😢',
  angry: '😠',
  surprise: '😲',
  fear: '😨',
  disgust: '🤢',
  neutral: '😐'
};

export const EMOTION_LABELS: { [emotion: string]: string } = {
  happy: 'Feliz',
  sad: 'Triste',
  angry: 'Enojado',
  surprise: 'Sorprendido',
  fear: 'Miedo',
  disgust: 'Disgusto',
  neutral: 'Neutral'
};
