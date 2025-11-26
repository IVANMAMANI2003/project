"""
Módulo de reconocimiento facial para el sistema de asistencia.
"""

import logging
import os
import pickle
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

from config import Config

logger = logging.getLogger(__name__)

class FaceRecognitionModel:
    """
    Modelo de reconocimiento facial para identificar estudiantes.
    """
    
    def __init__(self, tolerance: float = None):
        """
        Inicializa el modelo de reconocimiento facial.
        
        Args:
            tolerance (float): Tolerancia para el reconocimiento facial (0.0-1.0)
        """
        self.tolerance = tolerance or Config.FACE_RECOGNITION_TOLERANCE
        self.known_face_encodings = []
        self.known_face_names = []
        self.known_face_ids = []
        self.model_path = os.path.join(Config.MODELS_PATH, 'face_encodings.pkl')
        
        # Crear directorio de modelos si no existe
        os.makedirs(Config.MODELS_PATH, exist_ok=True)
        
        # Cargar encodings existentes
        self.load_face_encodings()
        
        logger.info(f"Modelo de reconocimiento facial inicializado con tolerancia: {self.tolerance}")
    
    def load_face_encodings(self) -> None:
        """
        Carga los encodings faciales desde el archivo de modelo.
        """
        try:
            if os.path.exists(self.model_path):
                with open(self.model_path, 'rb') as f:
                    data = pickle.load(f)
                    self.known_face_encodings = data.get('encodings', [])
                    self.known_face_names = data.get('names', [])
                    self.known_face_ids = data.get('ids', [])
                logger.info(f"Cargados {len(self.known_face_encodings)} encodings faciales")
            else:
                logger.info("No se encontró archivo de encodings faciales, iniciando con lista vacía")
        except Exception as e:
            logger.error(f"Error al cargar encodings faciales: {e}")
            self.known_face_encodings = []
            self.known_face_names = []
            self.known_face_ids = []
    
    def save_face_encodings(self) -> None:
        """
        Guarda los encodings faciales en el archivo de modelo.
        """
        try:
            data = {
                'encodings': self.known_face_encodings,
                'names': self.known_face_names,
                'ids': self.known_face_ids
            }
            with open(self.model_path, 'wb') as f:
                pickle.dump(data, f)
            logger.info(f"Guardados {len(self.known_face_encodings)} encodings faciales")
        except Exception as e:
            logger.error(f"Error al guardar encodings faciales: {e}")
    
    def add_student_face(self, student_id: str, student_name: str, image_path: str) -> bool:
        """
        Añade un nuevo estudiante al sistema de reconocimiento.
        
        Args:
            student_id (str): ID único del estudiante
            student_name (str): Nombre del estudiante
            image_path (str): Ruta de la imagen del estudiante
            
        Returns:
            bool: True si se añadió exitosamente, False en caso contrario
        """
        try:
            # Verificar si el estudiante ya existe
            if student_id in self.known_face_ids:
                logger.warning(f"Estudiante {student_id} ya existe en el sistema")
                return False
            
            # Cargar y procesar la imagen
            image = cv2.imread(image_path)
            if image is None:
                logger.error(f"No se pudo cargar la imagen: {image_path}")
                return False
            
            # Detectar cara usando OpenCV
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)
            
            if len(faces) == 0:
                logger.error(f"No se detectó cara en la imagen: {image_path}")
                return False
            
            # Usar la primera cara detectada
            x, y, w, h = faces[0]
            face_region = gray[y:y+h, x:x+w]
            
            # Redimensionar a tamaño estándar
            face_encoding = cv2.resize(face_region, (100, 100))
            
            # Añadir a las listas
            self.known_face_encodings.append(face_encoding)
            self.known_face_names.append(student_name)
            self.known_face_ids.append(student_id)
            
            # Guardar los encodings actualizados
            self.save_face_encodings()
            
            logger.info(f"Estudiante {student_name} ({student_id}) añadido exitosamente")
            return True
            
        except Exception as e:
            logger.error(f"Error al añadir estudiante {student_id}: {e}")
            return False
    
    def add_student_face_with_encoding(self, student_id: str, student_name: str, face_encoding: np.ndarray) -> bool:
        """
        Añade un nuevo estudiante al sistema de reconocimiento con encoding directo.
        
        Args:
            student_id (str): ID único del estudiante
            student_name (str): Nombre del estudiante
            face_encoding (np.ndarray): Encoding facial preprocesado
            
        Returns:
            bool: True si se añadió exitosamente, False en caso contrario
        """
        try:
            # Verificar si el estudiante ya existe
            if student_id in self.known_face_ids:
                logger.warning(f"Estudiante {student_id} ya existe en el sistema")
                return False
            
            # Agregar el encoding facial
            self.known_face_encodings.append(face_encoding)
            self.known_face_names.append(student_name)
            self.known_face_ids.append(student_id)
            
            logger.info(f"Estudiante {student_name} añadido exitosamente con ID {student_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error añadiendo estudiante {student_id}: {e}")
            return False
    
    def remove_student(self, student_id: str) -> bool:
        """
        Remueve un estudiante del sistema de reconocimiento.
        
        Args:
            student_id (str): ID del estudiante a remover
            
        Returns:
            bool: True si se removió exitosamente, False en caso contrario
        """
        try:
            if student_id not in self.known_face_ids:
                logger.warning(f"Estudiante {student_id} no encontrado")
                return False
            
            # Encontrar el índice del estudiante
            index = self.known_face_ids.index(student_id)
            
            # Remover de las listas
            del self.known_face_encodings[index]
            del self.known_face_names[index]
            del self.known_face_ids[index]
            
            # Guardar los encodings actualizados
            self.save_face_encodings()
            
            logger.info(f"Estudiante {student_id} removido exitosamente")
            return True
            
        except Exception as e:
            logger.error(f"Error al remover estudiante {student_id}: {e}")
            return False
    
    def detect_faces(self, frame: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Detecta caras en un frame de video.
        
        Args:
            frame (np.ndarray): Frame de video a procesar
            
        Returns:
            List[Tuple[int, int, int, int]]: Lista de tuplas (x, y, w, h) de caras detectadas
        """
        try:
            # Convertir a escala de grises
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detectar caras usando OpenCV
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)
            
            return faces.tolist() if len(faces) > 0 else []
            
        except Exception as e:
            logger.error(f"Error detectando caras: {e}")
            return []

    def recognize_faces(self, frame: np.ndarray, face_locations: List[Tuple[int, int, int, int]] = None) -> List[Dict]:
        """
        Reconoce caras en un frame de video.
        
        Args:
            frame (np.ndarray): Frame de video a procesar
            
        Returns:
            List[Dict]: Lista de diccionarios con información de caras reconocidas
        """
        try:
            # Convertir a escala de grises
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Usar ubicaciones de caras pasadas como parámetro o detectar nuevas
            if face_locations is None:
                face_locations = self.detect_faces(frame)
            
            recognized_faces = []
            
            for (x, y, w, h) in face_locations:
                # Extraer región de la cara
                face_region = gray[y:y+h, x:x+w]
                face_encoding = cv2.resize(face_region, (100, 100))
                
                # Comparar con caras conocidas usando correlación
                best_match_index = -1
                best_confidence = 0.0
                
                for i, known_encoding in enumerate(self.known_face_encodings):
                    # Calcular correlación normalizada
                    correlation = cv2.matchTemplate(face_encoding, known_encoding, cv2.TM_CCOEFF_NORMED)[0][0]
                    
                    if correlation > best_confidence:
                        best_confidence = correlation
                        best_match_index = i
                
                # Verificar si la coincidencia es suficientemente buena
                if best_match_index != -1 and best_confidence > self.tolerance:
                    recognized_faces.append({
                        'student_id': self.known_face_ids[best_match_index],
                        'student_name': self.known_face_names[best_match_index],
                        'confidence': best_confidence,
                        'face_location': (y, x + w, y + h, x),
                        'face_encoding': face_encoding
                    })
                else:
                    # Cara no reconocida
                    recognized_faces.append({
                        'student_id': None,
                        'student_name': 'Desconocido',
                        'confidence': 0.0,
                        'face_location': (y, x + w, y + h, x),
                        'face_encoding': face_encoding
                    })
            
            return recognized_faces
            
        except Exception as e:
            logger.error(f"Error en reconocimiento facial: {e}")
            return []
    
    def get_student_count(self) -> int:
        """
        Retorna el número de estudiantes registrados.
        
        Returns:
            int: Número de estudiantes registrados
        """
        return len(self.known_face_ids)
    
    def get_student_list(self) -> List[Dict]:
        """
        Retorna la lista de estudiantes registrados.
        
        Returns:
            List[Dict]: Lista de estudiantes con su información
        """
        return [
            {
                'id': student_id,
                'name': student_name
            }
            for student_id, student_name in zip(self.known_face_ids, self.known_face_names)
        ]
