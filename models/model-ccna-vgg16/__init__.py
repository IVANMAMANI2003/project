"""
Módulo CNN-VGG16 para reconocimiento de emociones
Adaptado del proyecto /entrenar para integración con el sistema de asistencia
"""

from .emotion_cnn import EmotionCNN
from .emotion_predictor import EmotionPredictor
from .data_processor import DataProcessor

__all__ = ['EmotionCNN', 'EmotionPredictor', 'DataProcessor']
