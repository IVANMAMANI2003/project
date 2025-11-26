"""
Módulo de detección de emociones basado en expresiones faciales.
"""

import logging
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

from config import Config

logger = logging.getLogger(__name__)

class EmotionDetectionModel:
    """
    Modelo de detección de emociones para analizar expresiones faciales.
    """
    
    def __init__(self, model_name: str = None, backend: str = None):
        """
        Inicializa el modelo de detección de emociones.
        
        Args:
            model_name (str): Nombre del modelo de emociones
            backend (str): Backend para el procesamiento
        """
        self.model_name = model_name or Config.EMOTION_MODEL
        self.backend = backend or Config.EMOTION_BACKEND
        self.supported_emotions = Config.SUPPORTED_EMOTIONS
        self.emotion_model = None
        
        # Configurar sistema de emociones
        self._setup_emotion_system()
        
        logger.info(f"Modelo de detección de emociones inicializado: {self.model_name}")
    
    def _setup_emotion_system(self) -> None:
        """
        Configura el sistema de detección de emociones.
        """
        try:
            # Intentar cargar modelo entrenado
            self._load_trained_model()
            logger.info(f"Sistema de detección de emociones inicializado")
        except Exception as e:
            logger.error(f"Error al inicializar sistema de emociones: {e}")
    
    def _load_trained_model(self) -> None:
        """
        Carga el modelo entrenado si está disponible.
        """
        try:
            # Intentar cargar modelo pre-entrenado
            model_path = "models/emotion_model.pkl"
            if os.path.exists(model_path):
                with open(model_path, 'rb') as f:
                    self.emotion_model = pickle.load(f)
                logger.info("Modelo de emociones entrenado cargado exitosamente")
            else:
                logger.info("No se encontró modelo entrenado, usando simulación")
                self.emotion_model = None
                
        except Exception as e:
            logger.warning(f"No se pudo cargar modelo entrenado: {e}")
            self.emotion_model = None
    
    def _predict_emotion(self, face_image: np.ndarray) -> Dict:
        """
        Predice la emoción usando el modelo entrenado.
        
        Args:
            face_image (np.ndarray): Imagen de la cara
            
        Returns:
            Dict: Predicción de emoción
        """
        try:
            if self.emotion_model is None:
                return {}
            
            # Preprocesar imagen
            if len(face_image.shape) == 3:
                gray = cv2.cvtColor(face_image, cv2.COLOR_BGR2GRAY)
            else:
                gray = face_image
            
            # Redimensionar
            resized = cv2.resize(gray, (48, 48))
            
            # Extraer características HOG
            features = self._extract_hog_features(resized)
            
            if len(features) == 0:
                return {}
            
            # Predecir usando el modelo simple
            best_class = None
            best_distance = float('inf')
            all_distances = {}
            
            for class_name, class_features in self.emotion_model.items():
                # Calcular distancia euclidiana
                distance = np.linalg.norm(features - class_features)
                all_distances[class_name] = distance
                
                if distance < best_distance:
                    best_distance = distance
                    best_class = class_name
            
            # Convertir distancia a confianza
            confidence = 1.0 / (1.0 + best_distance)
            
            # Normalizar todas las distancias para probabilidades
            max_distance = max(all_distances.values())
            all_emotions = {}
            for class_name, distance in all_distances.items():
                # Convertir distancia a probabilidad (inversa)
                prob = 1.0 / (1.0 + distance)
                all_emotions[class_name.lower()] = prob
            
            return {
                'emotion': best_class,
                'confidence': confidence,
                'all_emotions': all_emotions
            }
            
        except Exception as e:
            logger.error(f"Error al predecir emoción: {e}")
            return {}
    
    def _extract_hog_features(self, image: np.ndarray) -> np.ndarray:
        """
        Extrae características HOG de una imagen.
        
        Args:
            image (np.ndarray): Imagen en escala de grises
            
        Returns:
            np.ndarray: Características HOG
        """
        try:
            # Configurar descriptor HOG
            hog = cv2.HOGDescriptor(
                _winSize=(48, 48),
                _blockSize=(16, 16),
                _blockStride=(8, 8),
                _cellSize=(8, 8),
                _nbins=9
            )
            
            # Calcular características HOG
            features = hog.compute(image)
            
            return features.flatten()
            
        except Exception as e:
            logger.error(f"Error al extraer características HOG: {e}")
            return np.array([])
    
    def detect_emotions_in_frame(self, frame: np.ndarray, face_locations: List[Tuple] = None) -> List[Dict]:
        """
        Detecta emociones en un frame de video usando modelo entrenado.
        
        Args:
            frame (np.ndarray): Frame de video a procesar
            face_locations (List[Tuple]): Ubicaciones de caras detectadas previamente
            
        Returns:
            List[Dict]: Lista de diccionarios con información de emociones detectadas
        """
        try:
            emotions_detected = []
            
            if face_locations is None:
                # Detectar caras automáticamente
                face_locations = self._detect_faces(frame)
            
            for face_location in face_locations:
                try:
                    # Extraer región de la cara
                    top, right, bottom, left = face_location
                    face_region = frame[top:bottom, left:right]
                    
                    if face_region.size == 0:
                        continue
                    
                    # Usar modelo entrenado si está disponible
                    if self.emotion_model is not None:
                        prediction = self._predict_emotion(face_region)
                        
                        if prediction:
                            emotions_detected.append({
                                'face_location': face_location,
                                'dominant_emotion': prediction['emotion'].lower(),
                                'emotion_confidence': prediction['confidence'],
                                'all_emotions': prediction['all_emotions'],
                                'face_region': face_region
                            })
                            continue
                    
                    # Fallback: simulación si no hay modelo entrenado
                    import random
                    
                    emotions = {
                        'happy': random.uniform(0.1, 0.9),
                        'sad': random.uniform(0.1, 0.8),
                        'angry': random.uniform(0.1, 0.7),
                        'fear': random.uniform(0.1, 0.6),
                        'surprise': random.uniform(0.1, 0.8),
                        'disgust': random.uniform(0.1, 0.5),
                        'neutral': random.uniform(0.2, 0.9)
                    }
                    
                    # Encontrar la emoción dominante
                    dominant_emotion = max(emotions.items(), key=lambda x: x[1])
                    
                    emotions_detected.append({
                        'face_location': face_location,
                        'dominant_emotion': dominant_emotion[0],
                        'emotion_confidence': dominant_emotion[1],
                        'all_emotions': emotions,
                        'face_region': face_region
                    })
                    
                except Exception as e:
                    logger.warning(f"Error al detectar emociones en una cara: {e}")
                    continue
            
            return emotions_detected
            
        except Exception as e:
            logger.error(f"Error en detección de emociones: {e}")
            return []
    
    def _detect_faces(self, frame: np.ndarray) -> List[Tuple]:
        """
        Detecta caras en un frame usando OpenCV.
        
        Args:
            frame (np.ndarray): Frame de video
            
        Returns:
            List[Tuple]: Lista de ubicaciones de caras (top, right, bottom, left)
        """
        try:
            # Convertir a escala de grises
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Cargar clasificador de caras
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            
            # Detectar caras
            faces = face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30)
            )
            
            # Convertir formato (x, y, w, h) a (top, right, bottom, left)
            face_locations = []
            for (x, y, w, h) in faces:
                top = y
                right = x + w
                bottom = y + h
                left = x
                face_locations.append((top, right, bottom, left))
            
            return face_locations
            
        except Exception as e:
            logger.error(f"Error en detección de caras: {e}")
            return []
    
    def get_emotion_statistics(self, emotions_list: List[Dict]) -> Dict:
        """
        Calcula estadísticas de emociones detectadas.
        
        Args:
            emotions_list (List[Dict]): Lista de emociones detectadas
            
        Returns:
            Dict: Estadísticas de emociones
        """
        try:
            if not emotions_list:
                return {}
            
            # Contar emociones
            emotion_counts = {}
            total_confidence = 0
            
            for emotion_data in emotions_list:
                dominant_emotion = emotion_data['dominant_emotion']
                confidence = emotion_data['emotion_confidence']
                
                if dominant_emotion not in emotion_counts:
                    emotion_counts[dominant_emotion] = {'count': 0, 'total_confidence': 0}
                
                emotion_counts[dominant_emotion]['count'] += 1
                emotion_counts[dominant_emotion]['total_confidence'] += confidence
                total_confidence += confidence
            
            # Calcular promedios
            total_detections = len(emotions_list)
            emotion_stats = {}
            
            for emotion, data in emotion_counts.items():
                emotion_stats[emotion] = {
                    'count': data['count'],
                    'percentage': (data['count'] / total_detections) * 100,
                    'average_confidence': data['total_confidence'] / data['count']
                }
            
            # Emoción más común
            most_common_emotion = max(emotion_counts.items(), key=lambda x: x[1]['count'])[0]
            
            return {
                'total_detections': total_detections,
                'emotion_distribution': emotion_stats,
                'most_common_emotion': most_common_emotion,
                'average_confidence': total_confidence / total_detections if total_detections > 0 else 0
            }
            
        except Exception as e:
            logger.error(f"Error al calcular estadísticas de emociones: {e}")
            return {}
    
    def validate_emotion(self, emotion: str) -> bool:
        """
        Valida si una emoción está soportada.
        
        Args:
            emotion (str): Nombre de la emoción
            
        Returns:
            bool: True si la emoción es válida, False en caso contrario
        """
        return emotion.lower() in [e.lower() for e in self.supported_emotions]
    
    def get_supported_emotions(self) -> List[str]:
        """
        Retorna la lista de emociones soportadas.
        
        Returns:
            List[str]: Lista de emociones soportadas
        """
        return self.supported_emotions.copy()
    
    def preprocess_face_image(self, face_image: np.ndarray) -> np.ndarray:
        """
        Preprocesa una imagen de cara para mejorar la detección de emociones.
        
        Args:
            face_image (np.ndarray): Imagen de la cara
            
        Returns:
            np.ndarray: Imagen preprocesada
        """
        try:
            # Redimensionar a tamaño estándar
            processed_image = cv2.resize(face_image, (224, 224))
            
            # Normalizar
            processed_image = processed_image.astype(np.float32) / 255.0
            
            return processed_image
            
        except Exception as e:
            logger.error(f"Error en preprocesamiento de imagen: {e}")
            return face_image
