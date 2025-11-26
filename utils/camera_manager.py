"""
Gestor de cámara para el sistema de visión computacional.
"""

import logging
from typing import Optional, Tuple

import cv2
import numpy as np

from config import Config

logger = logging.getLogger(__name__)

class CameraManager:
    """
    Gestor de cámara para captura de video en tiempo real.
    """
    
    def __init__(self, camera_index: int = None, width: int = None, height: int = None):
        """
        Inicializa el gestor de cámara.
        
        Args:
            camera_index (int): Índice de la cámara
            width (int): Ancho del video
            height (int): Alto del video
        """
        self.camera_index = camera_index or Config.CAMERA_INDEX
        self.width = width or Config.CAMERA_WIDTH
        self.height = height or Config.CAMERA_HEIGHT
        self.cap = None
        self.is_initialized = False
        
        logger.info(f"Gestor de cámara inicializado - Índice: {self.camera_index}, Resolución: {self.width}x{self.height}")
    
    def initialize_camera(self) -> bool:
        """
        Inicializa la cámara.
        
        Returns:
            bool: True si se inicializó exitosamente
        """
        try:
            self.cap = cv2.VideoCapture(self.camera_index)
            
            if not self.cap.isOpened():
                logger.error(f"No se pudo abrir la cámara con índice {self.camera_index}")
                return False
            
            # Configurar resolución
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            
            # Verificar configuración
            actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            logger.info(f"Cámara inicializada - Resolución actual: {actual_width}x{actual_height}")
            
            self.is_initialized = True
            return True
            
        except Exception as e:
            logger.error(f"Error al inicializar cámara: {e}")
            return False
    
    def read_frame(self) -> Optional[np.ndarray]:
        """
        Lee un frame de la cámara.
        
        Returns:
            Optional[np.ndarray]: Frame capturado o None si hay error
        """
        try:
            if not self.is_initialized or self.cap is None:
                logger.error("Cámara no inicializada")
                return None
            
            ret, frame = self.cap.read()
            
            if not ret:
                logger.warning("No se pudo leer frame de la cámara")
                return None
            
            return frame
            
        except Exception as e:
            logger.error(f"Error al leer frame: {e}")
            return None
    
    def get_camera_info(self) -> dict:
        """
        Obtiene información de la cámara.
        
        Returns:
            dict: Información de la cámara
        """
        try:
            if not self.is_initialized or self.cap is None:
                return {}
            
            return {
                'camera_index': self.camera_index,
                'width': int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                'height': int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                'fps': self.cap.get(cv2.CAP_PROP_FPS),
                'is_opened': self.cap.isOpened()
            }
            
        except Exception as e:
            logger.error(f"Error al obtener información de cámara: {e}")
            return {}
    
    def set_resolution(self, width: int, height: int) -> bool:
        """
        Establece la resolución de la cámara.
        
        Args:
            width (int): Ancho deseado
            height (int): Alto deseado
            
        Returns:
            bool: True si se estableció exitosamente
        """
        try:
            if not self.is_initialized or self.cap is None:
                logger.error("Cámara no inicializada")
                return False
            
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
            
            # Verificar que se estableció correctamente
            actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            if actual_width == width and actual_height == height:
                self.width = width
                self.height = height
                logger.info(f"Resolución establecida: {width}x{height}")
                return True
            else:
                logger.warning(f"Resolución solicitada: {width}x{height}, actual: {actual_width}x{actual_height}")
                return False
                
        except Exception as e:
            logger.error(f"Error al establecer resolución: {e}")
            return False
    
    def release_camera(self) -> None:
        """
        Libera la cámara.
        """
        try:
            if self.cap is not None:
                self.cap.release()
                self.cap = None
                self.is_initialized = False
                logger.info("Cámara liberada")
        except Exception as e:
            logger.error(f"Error al liberar cámara: {e}")
    
    def __del__(self):
        """
        Destructor para liberar la cámara automáticamente.
        """
        self.release_camera()
