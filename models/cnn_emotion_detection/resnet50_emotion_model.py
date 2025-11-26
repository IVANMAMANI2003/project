"""
Módulo de inferencia para el modelo ResNet50 de emociones faciales.
Proporciona una interfaz simple para detectar emociones en imágenes y frames de video.
"""

import json
import logging
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

try:
    import tensorflow as tf
    from tensorflow import keras
except ImportError:
    raise ImportError("TensorFlow no está instalado. Instala con: pip install tensorflow")

try:
    from mtcnn import MTCNN
except ImportError:
    raise ImportError("MTCNN no está instalado. Instala con: pip install mtcnn")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ResNet50EmotionModel:
    """
    Modelo de detección de emociones faciales basado en ResNet50.
    """
    
    def __init__(self, model_path: str = None, image_size: Tuple[int, int] = (183, 183)):
        """
        Inicializa el modelo de emociones.
        
        Args:
            model_path: Ruta al modelo entrenado (.h5)
            image_size: Tamaño de imagen esperado por el modelo
        """
        self.image_size = image_size
        self.model_path = model_path or "models/cnn_emotion_detection/emotion_model_resnet50.h5"
        self.model = None
        self.emotion_classes = []
        self.mtcnn = MTCNN()
        
        # Cargar modelo
        self._load_model()
        
        # Cargar información del modelo
        self._load_model_info()
    
    def _load_model(self):
        """Carga el modelo entrenado."""
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(
                f"Modelo no encontrado en: {self.model_path}\n"
                f"Entrena el modelo primero ejecutando:\n"
                f"python models/cnn_emotion_detection/train_resnet50_emotion.py"
            )
        
        logger.info(f"📦 Cargando modelo desde: {self.model_path}")
        try:
            self.model = keras.models.load_model(self.model_path)
            logger.info("✅ Modelo cargado correctamente")
        except Exception as e:
            raise RuntimeError(f"Error al cargar el modelo: {e}")
    
    def _load_model_info(self):
        """Carga información del modelo (clases, etc.)."""
        info_path = "models/cnn_emotion_detection/model_info.json"
        
        if os.path.exists(info_path):
            try:
                with open(info_path, 'r') as f:
                    info = json.load(f)
                    self.emotion_classes = info.get('emotion_classes', [])
                    logger.info(f"✅ Información del modelo cargada: {len(self.emotion_classes)} clases")
            except Exception as e:
                logger.warning(f"⚠️  No se pudo cargar información del modelo: {e}")
                # Intentar inferir desde el modelo
                self._infer_classes_from_model()
        else:
            logger.warning("⚠️  Archivo de información no encontrado, infiriendo clases del modelo")
            self._infer_classes_from_model()
    
    def _infer_classes_from_model(self):
        """Infiere las clases de emociones desde el modelo."""
        if self.model is None:
            return
        
        # El número de clases es el tamaño de la capa de salida
        num_classes = self.model.output_shape[-1]
        
        # Nombres por defecto (basados en el dataset común)
        default_classes = ['Angry', 'Happy', 'Neutral', 'Sad', 'Surprise', 'Exciting']
        
        if num_classes <= len(default_classes):
            self.emotion_classes = default_classes[:num_classes]
        else:
            self.emotion_classes = [f'Emotion_{i}' for i in range(num_classes)]
        
        logger.info(f"ℹ️  Clases inferidas: {self.emotion_classes}")
    
    def detect_and_align_face(self, image: np.ndarray) -> Optional[Tuple[np.ndarray, Tuple[int, int, int, int]]]:
        """
        Detecta y alinea una cara en la imagen usando MTCNN.
        
        Args:
            image: Imagen en formato BGR (OpenCV)
            
        Returns:
            Tupla (imagen_cara, (x, y, w, h)) o None si no se detecta cara
        """
        try:
            # Convertir BGR a RGB para MTCNN
            if len(image.shape) == 2:
                image_rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
            else:
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Detectar caras
            faces = self.mtcnn.detect_faces(image_rgb)
            
            if not faces:
                return None
            
            # Obtener la cara con mayor confianza
            face = max(faces, key=lambda x: x['confidence'])
            x, y, w, h = face['box']
            
            # Añadir margen
            margin = 0.2
            x = max(0, int(x - w * margin))
            y = max(0, int(y - h * margin))
            w = int(w * (1 + 2 * margin))
            h = int(h * (1 + 2 * margin))
            
            # Extraer región de la cara
            face_region = image_rgb[y:y+h, x:x+w]
            
            if face_region.size == 0:
                return None
            
            # Redimensionar al tamaño esperado
            face_resized = cv2.resize(face_region, self.image_size)
            
            return (face_resized, (x, y, w, h))
            
        except Exception as e:
            logger.warning(f"Error al detectar cara: {e}")
            return None
    
    def predict_emotion(self, face_image: np.ndarray) -> Dict:
        """
        Predice la emoción en una imagen de cara.
        
        Args:
            face_image: Imagen de cara en RGB, tamaño (183, 183, 3), valores [0, 1]
            
        Returns:
            Diccionario con emoción dominante, confianza y todas las probabilidades
        """
        if self.model is None:
            raise RuntimeError("Modelo no cargado")
        
        # Asegurar que la imagen está en el formato correcto
        if face_image.dtype != np.float32:
            face_image = face_image.astype(np.float32) / 255.0
        
        # Asegurar que tiene 4 dimensiones (batch, height, width, channels)
        if len(face_image.shape) == 3:
            face_image = np.expand_dims(face_image, axis=0)
        
        # Predecir
        predictions = self.model.predict(face_image, verbose=0)
        
        # Obtener probabilidades
        probabilities = predictions[0]
        
        # Emoción dominante
        dominant_idx = np.argmax(probabilities)
        dominant_emotion = self.emotion_classes[dominant_idx]
        confidence = float(probabilities[dominant_idx])
        
        # Todas las emociones con sus probabilidades
        all_emotions = {
            self.emotion_classes[i]: float(prob)
            for i, prob in enumerate(probabilities)
        }
        
        return {
            'dominant_emotion': dominant_emotion,
            'confidence': confidence,
            'all_emotions': all_emotions
        }
    
    def detect_emotions_in_frame(self, frame: np.ndarray) -> List[Dict]:
        """
        Detecta emociones en un frame de video.
        
        Args:
            frame: Frame de video en formato BGR (OpenCV)
            
        Returns:
            Lista de diccionarios con información de emociones detectadas
        """
        results = []
        
        # Detectar y alinear cara
        face_result = self.detect_and_align_face(frame)
        
        if face_result is None:
            return results
        
        face_image, face_box = face_result
        
        # Predecir emoción
        emotion_result = self.predict_emotion(face_image)
        
        # Combinar resultados
        result = {
            'face_box': face_box,
            'dominant_emotion': emotion_result['dominant_emotion'],
            'confidence': emotion_result['confidence'],
            'all_emotions': emotion_result['all_emotions']
        }
        
        results.append(result)
        
        return results
    
    def detect_emotions_in_image(self, image_path: str) -> List[Dict]:
        """
        Detecta emociones en una imagen desde archivo.
        
        Args:
            image_path: Ruta a la imagen
            
        Returns:
            Lista de diccionarios con información de emociones detectadas
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Imagen no encontrada: {image_path}")
        
        # Leer imagen
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"No se pudo leer la imagen: {image_path}")
        
        return self.detect_emotions_in_frame(image)

