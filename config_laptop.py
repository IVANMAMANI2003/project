"""
Configuración específica para laptop con cámara integrada.
"""

import os

from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

class Config:
    """Configuración optimizada para laptop."""
    
    # Configuración de la base de datos PostgreSQL
    DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://postgres:123456@localhost:5432/attendance_system')
    
    # Configuración de la cámara (cámara integrada de laptop)
    CAMERA_INDEX = 0  # Cámara por defecto de la laptop
    CAMERA_WIDTH = 640
    CAMERA_HEIGHT = 480
    
    # Configuración de reconocimiento facial (OpenCV optimizado)
    FACE_RECOGNITION_TOLERANCE = 0.6
    FACE_DETECTION_MODEL = 'opencv'  # Usar OpenCV para mejor rendimiento en laptop
    
    # Configuración de detección de emociones (versión simplificada)
    EMOTION_MODEL = 'simplified'  # Versión simplificada para laptop
    EMOTION_BACKEND = 'opencv'
    
    # Configuración de archivos
    STUDENTS_DATABASE_PATH = 'database/students.db'
    REPORTS_PATH = 'reports/'
    MODELS_PATH = 'models/'
    
    # Configuración de reportes
    REPORT_FORMAT = 'pdf'
    REPORT_TEMPLATE = 'default'
    
    # Configuración de logging
    LOG_LEVEL = 'INFO'
    LOG_FILE = 'logs/system.log'
    
    # Configuración de tiempo (optimizado para laptop)
    ATTENDANCE_TIMEOUT = 30  # segundos
    EMOTION_DETECTION_INTERVAL = 5  # segundos
    
    # Emociones soportadas
    SUPPORTED_EMOTIONS = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']
    
    # Configuración de la interfaz (optimizada para laptop)
    UI_REFRESH_RATE = 30  # FPS
    SHOW_DEBUG_INFO = False  # Desactivar para mejor rendimiento
