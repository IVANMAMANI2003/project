"""
Configuración del sistema de visión computacional para asistencia y emociones.
"""

import os

from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

class Config:
    """Configuración principal del sistema."""
    
    # Configuración de la base de datos PostgreSQL
    DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://postgres:123456@localhost:5432/attendance_system')
    
    # Configuración de la cámara (usando cámara de laptop)
    CAMERA_INDEX = int(os.getenv('CAMERA_INDEX', 0))  # 0 = cámara por defecto de la laptop
    CAMERA_WIDTH = int(os.getenv('CAMERA_WIDTH', 640))
    CAMERA_HEIGHT = int(os.getenv('CAMERA_HEIGHT', 480))
    
    # Configuración de reconocimiento facial (usando OpenCV)
    FACE_RECOGNITION_TOLERANCE = float(os.getenv('FACE_RECOGNITION_TOLERANCE', 0.8))
    FACE_DETECTION_MODEL = os.getenv('FACE_DETECTION_MODEL', 'opencv')  # opencv para cámara de laptop
    
    # Configuración de detección de emociones (versión simplificada)
    EMOTION_MODEL = os.getenv('EMOTION_MODEL', 'simplified')  # versión simplificada para laptop
    EMOTION_BACKEND = os.getenv('EMOTION_BACKEND', 'opencv')
    
    # Configuración de archivos
    STUDENTS_DATABASE_PATH = os.getenv('STUDENTS_DATABASE_PATH', 'database/students.db')
    REPORTS_PATH = os.getenv('REPORTS_PATH', 'reports/')
    MODELS_PATH = os.getenv('MODELS_PATH', 'models/')
    
    # Configuración de reportes
    REPORT_FORMAT = os.getenv('REPORT_FORMAT', 'pdf')  # pdf o csv
    REPORT_TEMPLATE = os.getenv('REPORT_TEMPLATE', 'default')
    
    # Configuración de logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'logs/system.log')
    
    # Configuración de tiempo
    ATTENDANCE_TIMEOUT = int(os.getenv('ATTENDANCE_TIMEOUT', 30))  # segundos
    EMOTION_DETECTION_INTERVAL = int(os.getenv('EMOTION_DETECTION_INTERVAL', 5))  # segundos
    
    # Emociones soportadas
    SUPPORTED_EMOTIONS = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']
    
    # Configuración de la interfaz
    UI_REFRESH_RATE = int(os.getenv('UI_REFRESH_RATE', 30))  # FPS
    SHOW_DEBUG_INFO = os.getenv('SHOW_DEBUG_INFO', 'false').lower() == 'true'
