"""
Módulo de base de datos para el sistema de asistencia y emociones.
"""

from .database_manager import DatabaseManager
from .models import Attendance, ClassSession, EmotionRecord, Student

__all__ = ['DatabaseManager', 'Student', 'Attendance', 'EmotionRecord', 'ClassSession']
