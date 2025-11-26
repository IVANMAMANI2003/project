"""
Validador de datos para el sistema de asistencia y emociones.
"""

import logging
import re
from datetime import datetime
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

class DataValidator:
    """
    Validador de datos para el sistema.
    """
    
    def __init__(self):
        """
        Inicializa el validador de datos.
        """
        # Patrones de validación
        self.email_pattern = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
        self.phone_pattern = re.compile(r'^\+?[\d\s\-\(\)]{10,}$')
        self.student_code_pattern = re.compile(r'^[A-Z0-9]{6,12}$')
        
        logger.info("Validador de datos inicializado")
    
    def validate_student_data(self, student_data: Dict) -> Dict[str, Any]:
        """
        Valida los datos de un estudiante.
        
        Args:
            student_data (Dict): Datos del estudiante
            
        Returns:
            Dict[str, Any]: Resultado de la validación
        """
        errors = []
        warnings = []
        
        # Validar campos requeridos
        required_fields = ['student_code', 'first_name', 'last_name']
        for field in required_fields:
            if field not in student_data or not student_data[field]:
                errors.append(f"Campo requerido faltante: {field}")
        
        # Validar código de estudiante
        if 'student_code' in student_data:
            if not self.student_code_pattern.match(student_data['student_code']):
                errors.append("Código de estudiante inválido. Debe contener solo letras mayúsculas y números (6-12 caracteres)")
        
        # Validar nombres
        if 'first_name' in student_data:
            if len(student_data['first_name'].strip()) < 2:
                errors.append("El nombre debe tener al menos 2 caracteres")
            if not student_data['first_name'].replace(' ', '').isalpha():
                errors.append("El nombre solo puede contener letras y espacios")
        
        if 'last_name' in student_data:
            if len(student_data['last_name'].strip()) < 2:
                errors.append("El apellido debe tener al menos 2 caracteres")
            if not student_data['last_name'].replace(' ', '').isalpha():
                errors.append("El apellido solo puede contener letras y espacios")
        
        # Validar email
        if 'email' in student_data and student_data['email']:
            if not self.email_pattern.match(student_data['email']):
                errors.append("Formato de email inválido")
        
        # Validar teléfono
        if 'phone' in student_data and student_data['phone']:
            if not self.phone_pattern.match(student_data['phone']):
                warnings.append("Formato de teléfono puede ser inválido")
        
        # Validar semestre
        if 'semester' in student_data and student_data['semester']:
            try:
                semester = int(student_data['semester'])
                if semester < 1 or semester > 20:
                    warnings.append("El semestre debe estar entre 1 y 20")
            except (ValueError, TypeError):
                errors.append("El semestre debe ser un número entero")
        
        return {
            'is_valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }
    
    def validate_attendance_data(self, attendance_data: Dict) -> Dict[str, Any]:
        """
        Valida los datos de asistencia.
        
        Args:
            attendance_data (Dict): Datos de asistencia
            
        Returns:
            Dict[str, Any]: Resultado de la validación
        """
        errors = []
        warnings = []
        
        # Validar campos requeridos
        required_fields = ['student_id', 'class_session_id']
        for field in required_fields:
            if field not in attendance_data or not attendance_data[field]:
                errors.append(f"Campo requerido faltante: {field}")
        
        # Validar confidence_score
        if 'confidence_score' in attendance_data and attendance_data['confidence_score'] is not None:
            try:
                confidence = float(attendance_data['confidence_score'])
                if confidence < 0 or confidence > 1:
                    warnings.append("El score de confianza debe estar entre 0 y 1")
            except (ValueError, TypeError):
                errors.append("El score de confianza debe ser un número")
        
        # Validar attendance_time
        if 'attendance_time' in attendance_data and attendance_data['attendance_time']:
            if not isinstance(attendance_data['attendance_time'], datetime):
                try:
                    # Intentar convertir a datetime
                    datetime.fromisoformat(str(attendance_data['attendance_time']))
                except (ValueError, TypeError):
                    errors.append("Formato de fecha y hora inválido")
        
        return {
            'is_valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }
    
    def validate_emotion_data(self, emotion_data: Dict) -> Dict[str, Any]:
        """
        Valida los datos de emoción.
        
        Args:
            emotion_data (Dict): Datos de emoción
            
        Returns:
            Dict[str, Any]: Resultado de la validación
        """
        errors = []
        warnings = []
        
        # Validar campos requeridos
        required_fields = ['emotion_detected', 'confidence_score', 'class_session_id']
        for field in required_fields:
            if field not in emotion_data or emotion_data[field] is None:
                errors.append(f"Campo requerido faltante: {field}")
        
        # Validar emoción detectada
        if 'emotion_detected' in emotion_data:
            valid_emotions = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']
            if emotion_data['emotion_detected'] not in valid_emotions:
                errors.append(f"Emoción inválida. Debe ser una de: {', '.join(valid_emotions)}")
        
        # Validar confidence_score
        if 'confidence_score' in emotion_data and emotion_data['confidence_score'] is not None:
            try:
                confidence = float(emotion_data['confidence_score'])
                if confidence < 0 or confidence > 1:
                    errors.append("El score de confianza debe estar entre 0 y 1")
                elif confidence < 0.3:
                    warnings.append("Score de confianza muy bajo, puede indicar detección poco confiable")
            except (ValueError, TypeError):
                errors.append("El score de confianza debe ser un número")
        
        # Validar detection_time
        if 'detection_time' in emotion_data and emotion_data['detection_time']:
            if not isinstance(emotion_data['detection_time'], datetime):
                try:
                    datetime.fromisoformat(str(emotion_data['detection_time']))
                except (ValueError, TypeError):
                    errors.append("Formato de fecha y hora de detección inválido")
        
        return {
            'is_valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }
    
    def validate_class_session_data(self, session_data: Dict) -> Dict[str, Any]:
        """
        Valida los datos de sesión de clase.
        
        Args:
            session_data (Dict): Datos de la sesión
            
        Returns:
            Dict[str, Any]: Resultado de la validación
        """
        errors = []
        warnings = []
        
        # Validar campos requeridos
        required_fields = ['session_name', 'course_code', 'instructor_name', 'start_time']
        for field in required_fields:
            if field not in session_data or not session_data[field]:
                errors.append(f"Campo requerido faltante: {field}")
        
        # Validar nombre de sesión
        if 'session_name' in session_data:
            if len(session_data['session_name'].strip()) < 3:
                errors.append("El nombre de la sesión debe tener al menos 3 caracteres")
        
        # Validar código de curso
        if 'course_code' in session_data:
            if len(session_data['course_code'].strip()) < 3:
                errors.append("El código del curso debe tener al menos 3 caracteres")
        
        # Validar instructor
        if 'instructor_name' in session_data:
            if len(session_data['instructor_name'].strip()) < 3:
                errors.append("El nombre del instructor debe tener al menos 3 caracteres")
        
        # Validar fechas
        if 'start_time' in session_data and session_data['start_time']:
            if not isinstance(session_data['start_time'], datetime):
                try:
                    datetime.fromisoformat(str(session_data['start_time']))
                except (ValueError, TypeError):
                    errors.append("Formato de fecha y hora de inicio inválido")
        
        if 'end_time' in session_data and session_data['end_time']:
            if not isinstance(session_data['end_time'], datetime):
                try:
                    end_time = datetime.fromisoformat(str(session_data['end_time']))
                    if 'start_time' in session_data and session_data['start_time']:
                        start_time = session_data['start_time']
                        if isinstance(start_time, str):
                            start_time = datetime.fromisoformat(start_time)
                        if end_time <= start_time:
                            warnings.append("La hora de fin debe ser posterior a la hora de inicio")
                except (ValueError, TypeError):
                    errors.append("Formato de fecha y hora de fin inválido")
        
        return {
            'is_valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }
    
    def validate_face_encoding(self, encoding_data: Any) -> Dict[str, Any]:
        """
        Valida los datos de encoding facial.
        
        Args:
            encoding_data (Any): Datos de encoding facial
            
        Returns:
            Dict[str, Any]: Resultado de la validación
        """
        errors = []
        warnings = []
        
        if encoding_data is None:
            errors.append("Encoding facial no puede ser nulo")
            return {'is_valid': False, 'errors': errors, 'warnings': warnings}
        
        # Verificar que sea un array numpy o lista
        if not hasattr(encoding_data, '__len__'):
            errors.append("Encoding facial debe ser un array o lista")
            return {'is_valid': False, 'errors': errors, 'warnings': warnings}
        
        # Verificar longitud típica de face_recognition (128 elementos)
        if len(encoding_data) != 128:
            warnings.append(f"Longitud inusual del encoding facial: {len(encoding_data)} (esperado: 128)")
        
        # Verificar que todos los elementos sean números
        try:
            for i, value in enumerate(encoding_data):
                float(value)
        except (ValueError, TypeError):
            errors.append(f"Elemento {i} del encoding facial no es un número válido")
        
        return {
            'is_valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }
    
    def sanitize_string(self, text: str, max_length: int = None) -> str:
        """
        Sanitiza una cadena de texto.
        
        Args:
            text (str): Texto a sanitizar
            max_length (int): Longitud máxima permitida
            
        Returns:
            str: Texto sanitizado
        """
        if not text:
            return ""
        
        # Remover caracteres de control y espacios extra
        sanitized = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', str(text))
        sanitized = re.sub(r'\s+', ' ', sanitized).strip()
        
        # Limitar longitud si se especifica
        if max_length and len(sanitized) > max_length:
            sanitized = sanitized[:max_length]
            warnings.append(f"Texto truncado a {max_length} caracteres")
        
        return sanitized
    
    def validate_file_path(self, file_path: str, allowed_extensions: List[str] = None) -> Dict[str, Any]:
        """
        Valida una ruta de archivo.
        
        Args:
            file_path (str): Ruta del archivo
            allowed_extensions (List[str]): Extensiones permitidas
            
        Returns:
            Dict[str, Any]: Resultado de la validación
        """
        errors = []
        warnings = []
        
        if not file_path:
            errors.append("Ruta de archivo no puede estar vacía")
            return {'is_valid': False, 'errors': errors, 'warnings': warnings}
        
        # Verificar caracteres peligrosos
        dangerous_chars = ['..', '~', '$', '`']
        for char in dangerous_chars:
            if char in file_path:
                errors.append(f"Ruta de archivo contiene caracteres peligrosos: {char}")
        
        # Verificar extensión
        if allowed_extensions:
            file_ext = file_path.lower().split('.')[-1] if '.' in file_path else ''
            if file_ext not in [ext.lower() for ext in allowed_extensions]:
                errors.append(f"Extensión de archivo no permitida: {file_ext}")
        
        return {
            'is_valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }
