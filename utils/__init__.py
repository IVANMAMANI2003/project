"""
Módulo de utilidades para el sistema de asistencia y emociones.
"""

from .camera_manager import CameraManager
from .data_validator import DataValidator
from .logger_config import setup_logging

__all__ = ['CameraManager', 'setup_logging', 'DataValidator']
