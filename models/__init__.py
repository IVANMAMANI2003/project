"""
Módulo de modelos para el sistema de reconocimiento facial y detección de emociones.
"""

from .emotion_detection import EmotionDetectionModel
from .face_recognition import FaceRecognitionModel

__all__ = ['FaceRecognitionModel', 'EmotionDetectionModel']
