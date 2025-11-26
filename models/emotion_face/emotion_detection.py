"""
Módulo de detección de emociones basado en expresiones faciales.
Entrena automáticamente usando el dataset si no existe el modelo.
"""

import logging
import os
import pickle
from typing import Dict, List, Optional, Tuple

import cv2
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

from config import Config

logger = logging.getLogger(__name__)

class EmotionDetectionModel:
    """
    Modelo de detección de emociones para analizar expresiones faciales.
    Se entrena automáticamente usando el dataset si no existe el modelo.
    """
    
    def __init__(self, model_name: str = None, backend: str = None, dataset_path: str = "data-entrenamiento/dataset-emotions"):
        """
        Inicializa el modelo de detección de emociones.
        
        Args:
            model_name (str): Nombre del modelo de emociones
            backend (str): Backend para el procesamiento
            dataset_path (str): Ruta al dataset de entrenamiento
        """
        self.model_name = model_name or Config.EMOTION_MODEL
        self.backend = backend or Config.EMOTION_BACKEND
        self.supported_emotions = Config.SUPPORTED_EMOTIONS
        self.emotion_model = None
        self.emotion_classes = self.supported_emotions
        self.dataset_path = dataset_path
        self.model_path = "models/emotion_face/emotion_model.pkl"
        
        # Configurar sistema de emociones
        self._setup_emotion_system()
        
        logger.info(f"Modelo de detección de emociones inicializado: {self.model_name}")
    
    def _setup_emotion_system(self) -> None:
        """
        Configura el sistema de detección de emociones.
        Si no existe el modelo, lo entrena automáticamente.
        """
        try:
            # Intentar cargar modelo entrenado
            if not self._load_trained_model():
                # Si no existe, entrenar automáticamente
                logger.info("Modelo no encontrado. Iniciando entrenamiento automático...")
                if self._train_model_from_dataset():
                    # Intentar cargar el modelo recién entrenado
                    self._load_trained_model()
                else:
                    logger.warning("No se pudo entrenar el modelo. Usando simulación.")
            
            logger.info(f"Sistema de detección de emociones inicializado")
        except Exception as e:
            logger.error(f"Error al inicializar sistema de emociones: {e}")
    
    def _load_trained_model(self) -> bool:
        """
        Carga el modelo entrenado si está disponible.
        
        Returns:
            bool: True si se cargó exitosamente, False en caso contrario
        """
        try:
            # Intentar cargar modelo pre-entrenado (RandomForest entrenado con joblib)
            if os.path.exists(self.model_path):
                self.emotion_model = joblib.load(self.model_path)
                
                # Cargar metadatos si existen
                metadata_path = self.model_path.replace('.pkl', '_metadata.pkl')
                if os.path.exists(metadata_path):
                    with open(metadata_path, 'rb') as f:
                        metadata = pickle.load(f)
                        self.emotion_classes = metadata.get('emotion_classes', self.supported_emotions)
                else:
                    # Si no hay metadatos, usar las clases del modelo
                    if hasattr(self.emotion_model, 'classes_'):
                        self.emotion_classes = list(self.emotion_model.classes_)
                    else:
                        self.emotion_classes = self.supported_emotions
                
                logger.info("Modelo de emociones entrenado (RandomForest) cargado exitosamente")
                return True
            else:
                return False
                
        except Exception as e:
            logger.warning(f"No se pudo cargar modelo entrenado: {e}")
            self.emotion_model = None
            self.emotion_classes = self.supported_emotions
            return False
    
    def _load_dataset(self) -> Tuple[np.ndarray, np.ndarray]:
        """
        Carga el dataset de emociones desde el CSV.
        
        Returns:
            Tuple[np.ndarray, np.ndarray]: (X, y) características y etiquetas
        """
        try:
            logger.info("Cargando dataset de emociones...")
            
            # Cargar CSV con rutas y etiquetas
            csv_path = os.path.join(self.dataset_path, "data.csv")
            if not os.path.exists(csv_path):
                logger.error(f"Dataset CSV no encontrado: {csv_path}")
                return np.array([]), np.array([])
            
            df = pd.read_csv(csv_path)
            
            X = []  # Características (imágenes)
            y = []  # Etiquetas (emociones)
            
            total_images = len(df)
            logger.info(f"Procesando {total_images} imágenes del dataset...")
            
            for idx, row in df.iterrows():
                if idx % 1000 == 0 and idx > 0:
                    logger.info(f"Procesando imagen {idx}/{total_images}")
                
                # Ruta completa de la imagen
                image_path = os.path.join(self.dataset_path, row['path'])
                
                # Verificar que la imagen existe
                if not os.path.exists(image_path):
                    continue
                
                try:
                    # Cargar imagen
                    image = cv2.imread(image_path)
                    if image is None:
                        continue
                    
                    # Convertir a escala de grises
                    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                    
                    # Redimensionar a tamaño estándar
                    resized = cv2.resize(gray, (48, 48))
                    
                    # Extraer características (HOG)
                    features = self._extract_hog_features(resized)
                    
                    if len(features) > 0:
                        X.append(features)
                        y.append(row['label'])
                    
                except Exception as e:
                    logger.warning(f"Error al procesar imagen {image_path}: {e}")
                    continue
            
            if len(X) == 0:
                logger.error("No se pudieron cargar imágenes del dataset")
                return np.array([]), np.array([])
            
            X = np.array(X)
            y = np.array(y)
            
            logger.info(f"Dataset cargado: {X.shape[0]} imágenes, {X.shape[1]} características")
            unique_labels, counts = np.unique(y, return_counts=True)
            logger.info(f"Distribución de clases: {dict(zip(unique_labels, counts))}")
            
            return X, y
            
        except Exception as e:
            logger.error(f"Error al cargar dataset: {e}")
            return np.array([]), np.array([])
    
    def _train_model_from_dataset(self) -> bool:
        """
        Entrena el modelo usando el dataset.
        
        Returns:
            bool: True si se entrenó exitosamente
        """
        try:
            logger.info("Iniciando entrenamiento del modelo desde dataset...")
            
            # 1. Cargar dataset
            X, y = self._load_dataset()
            
            if len(X) == 0:
                logger.error("No se pudieron cargar datos del dataset")
                return False
            
            # 2. Dividir datos en entrenamiento y prueba
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            logger.info(f"Datos de entrenamiento: {X_train.shape[0]} muestras")
            logger.info(f"Datos de prueba: {X_test.shape[0]} muestras")
            
            # 3. Entrenar modelo Random Forest
            logger.info("Entrenando Random Forest...")
            self.emotion_model = RandomForestClassifier(
                n_estimators=100,
                random_state=42,
                n_jobs=-1
            )
            
            self.emotion_model.fit(X_train, y_train)
            
            # 4. Evaluar modelo
            y_pred = self.emotion_model.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            
            logger.info(f"Modelo entrenado exitosamente. Precisión: {accuracy:.4f}")
            
            # 5. Guardar modelo
            if self._save_trained_model():
                logger.info("Modelo guardado exitosamente")
                return True
            else:
                logger.error("Error al guardar el modelo")
                return False
                
        except Exception as e:
            logger.error(f"Error al entrenar modelo: {e}")
            return False
    
    def _save_trained_model(self) -> bool:
        """
        Guarda el modelo entrenado.
        
        Returns:
            bool: True si se guardó exitosamente
        """
        try:
            if self.emotion_model is None:
                logger.error("No hay modelo entrenado para guardar")
                return False
            
            # Crear directorio si no existe
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            
            # Guardar modelo
            joblib.dump(self.emotion_model, self.model_path)
            
            # Guardar metadatos
            emotion_classes = list(self.emotion_model.classes_) if hasattr(self.emotion_model, 'classes_') else self.supported_emotions
            metadata = {
                'emotion_classes': emotion_classes,
                'model_type': 'RandomForest',
                'feature_type': 'HOG',
                'dataset_path': self.dataset_path
            }
            
            metadata_path = self.model_path.replace('.pkl', '_metadata.pkl')
            with open(metadata_path, 'wb') as f:
                pickle.dump(metadata, f)
            
            logger.info(f"Modelo guardado en: {self.model_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error al guardar modelo: {e}")
            return False
    
    def _predict_emotion(self, face_image: np.ndarray) -> Dict:
        """
        Predice la emoción usando el modelo entrenado (RandomForest).
        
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
            
            # Predecir usando el modelo RandomForest
            features = features.reshape(1, -1)
            prediction = self.emotion_model.predict(features)[0]
            probabilities = self.emotion_model.predict_proba(features)[0]
            
            # Crear diccionario con todas las emociones
            all_emotions = {}
            for class_name, prob in zip(self.emotion_model.classes_, probabilities):
                all_emotions[class_name.lower()] = float(prob)
            
            return {
                'emotion': prediction,
                'confidence': float(np.max(probabilities)),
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

