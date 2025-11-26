"""
Gestor de base de datos para el sistema de asistencia y emociones.
"""

import json
import logging
import os
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from sqlalchemy import and_, create_engine, func, or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from config import Config

from .models import (Attendance, Base, ClassSession, CnnEmotionRecord,
                     Conversation, ConversationTurn, EmotionRecord,
                     FacialEmotionRecord, Student, SystemConfiguration,
                     SystemLog)

logger = logging.getLogger(__name__)

class DatabaseManager:
    """
    Gestor principal de la base de datos del sistema.
    """
    
    def __init__(self, database_url: str = None):
        """
        Inicializa el gestor de base de datos.
        
        Args:
            database_url (str): URL de conexión a la base de datos
        """
        self.database_url = database_url or Config.DATABASE_URL
        self.engine = None
        self.SessionLocal = None
        self._initialize_database()
    
    def _initialize_database(self) -> None:
        """
        Inicializa la conexión a la base de datos y crea las tablas.
        """
        try:
            # Crear engine
            self.engine = create_engine(
                self.database_url,
                echo=False,  # Cambiar a True para debug SQL
                pool_pre_ping=True,
                pool_recycle=300
            )
            
            # Crear sesión local
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
            
            # Crear todas las tablas
            Base.metadata.create_all(bind=self.engine)
            
            logger.info("Base de datos inicializada exitosamente")
            
        except Exception as e:
            logger.error(f"Error al inicializar base de datos: {e}")
            raise
    
    def get_session(self) -> Session:
        """
        Obtiene una nueva sesión de base de datos.
        
        Returns:
            Session: Sesión de SQLAlchemy
        """
        return self.SessionLocal()
    
    def close_session(self, session: Session) -> None:
        """
        Cierra una sesión de base de datos.
        
        Args:
            session (Session): Sesión a cerrar
        """
        try:
            session.close()
        except Exception as e:
            logger.error(f"Error al cerrar sesión: {e}")
    
    # Métodos para estudiantes
    def create_student(self, student_data: Dict) -> Optional[Student]:
        """
        Crea un nuevo estudiante en la base de datos.
        
        Args:
            student_data (Dict): Datos del estudiante
            
        Returns:
            Optional[Student]: Estudiante creado o None si hay error
        """
        session = self.get_session()
        try:
            student = Student(**student_data)
            session.add(student)
            session.commit()
            session.refresh(student)
            logger.info(f"Estudiante creado: {student.student_code}")
            return student
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Error al crear estudiante: {e}")
            return None
        finally:
            self.close_session(session)
    
    def get_student_by_code(self, student_code: str) -> Optional[Student]:
        """
        Obtiene un estudiante por su código.
        
        Args:
            student_code (str): Código del estudiante
            
        Returns:
            Optional[Student]: Estudiante encontrado o None
        """
        session = self.get_session()
        try:
            return session.query(Student).filter(
                Student.student_code == student_code,
                Student.is_active == True
            ).first()
        except SQLAlchemyError as e:
            logger.error(f"Error al obtener estudiante: {e}")
            return None
        finally:
            self.close_session(session)
    
    def get_all_students(self) -> List[Student]:
        """
        Obtiene todos los estudiantes activos.
        
        Returns:
            List[Student]: Lista de estudiantes
        """
        session = self.get_session()
        try:
            return session.query(Student).filter(Student.is_active == True).all()
        except SQLAlchemyError as e:
            logger.error(f"Error al obtener estudiantes: {e}")
            return []
        finally:
            self.close_session(session)
    
    def update_student(self, student_id: str, update_data: Dict) -> bool:
        """
        Actualiza un estudiante.
        
        Args:
            student_id (str): ID del estudiante
            update_data (Dict): Datos a actualizar
            
        Returns:
            bool: True si se actualizó exitosamente
        """
        session = self.get_session()
        try:
            student = session.query(Student).filter(Student.id == student_id).first()
            if not student:
                return False
            
            for key, value in update_data.items():
                if hasattr(student, key):
                    setattr(student, key, value)
            
            student.updated_at = datetime.utcnow()
            session.commit()
            logger.info(f"Estudiante actualizado: {student_id}")
            return True
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Error al actualizar estudiante: {e}")
            return False
        finally:
            self.close_session(session)
    
    def update_student_photo(self, student_id: str, photo_path: str) -> bool:
        """
        Actualiza la foto de perfil de un estudiante.
        
        Args:
            student_id (str): ID del estudiante
            photo_path (str): Ruta de la foto de perfil
            
        Returns:
            bool: True si se actualizó exitosamente
        """
        return self.update_student(student_id, {"profile_image_path": photo_path})
    
    # Métodos para sesiones de clase
    def create_class_session(self, session_data: Dict) -> Optional[ClassSession]:
        """
        Crea una nueva sesión de clase.
        
        Args:
            session_data (Dict): Datos de la sesión
            
        Returns:
            Optional[ClassSession]: Sesión creada o None si hay error
        """
        session = self.get_session()
        try:
            class_session = ClassSession(**session_data)
            session.add(class_session)
            session.commit()
            session.refresh(class_session)
            logger.info(f"Sesión de clase creada: {class_session.session_name}")
            return class_session
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Error al crear sesión de clase: {e}")
            return None
        finally:
            self.close_session(session)
    
    def get_active_class_session(self) -> Optional[ClassSession]:
        """
        Obtiene la sesión de clase activa actual.
        
        Returns:
            Optional[ClassSession]: Sesión activa o None
        """
        session = self.get_session()
        try:
            return session.query(ClassSession).filter(
                ClassSession.is_active == True
            ).order_by(ClassSession.start_time.desc()).first()
        except SQLAlchemyError as e:
            logger.error(f"Error al obtener sesión activa: {e}")
            return None
        finally:
            self.close_session(session)
    
    # Métodos para asistencia
    def record_attendance(self, attendance_data: Dict) -> Optional[Attendance]:
        """
        Registra la asistencia de un estudiante.
        
        Args:
            attendance_data (Dict): Datos de asistencia
            
        Returns:
            Optional[Attendance]: Registro de asistencia o None si hay error
        """
        session = self.get_session()
        try:
            attendance = Attendance(**attendance_data)
            session.add(attendance)
            session.commit()
            session.refresh(attendance)
            logger.info(f"Asistencia registrada: {attendance.student_id}")
            return attendance
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Error al registrar asistencia: {e}")
            return None
        finally:
            self.close_session(session)
    
    def get_attendance_by_session(self, session_id: str) -> List[Attendance]:
        """
        Obtiene todas las asistencias de una sesión.
        
        Args:
            session_id (str): ID de la sesión
            
        Returns:
            List[Attendance]: Lista de asistencias
        """
        session = self.get_session()
        try:
            return session.query(Attendance).filter(
                Attendance.class_session_id == session_id
            ).all()
        except SQLAlchemyError as e:
            logger.error(f"Error al obtener asistencias: {e}")
            return []
        finally:
            self.close_session(session)
    
    # Métodos para emociones
    def record_emotion(self, emotion_data: Dict) -> Optional[EmotionRecord]:
        """
        Registra una emoción detectada.
        
        Args:
            emotion_data (Dict): Datos de la emoción
            
        Returns:
            Optional[EmotionRecord]: Registro de emoción o None si hay error
        """
        session = self.get_session()
        try:
            emotion_record = EmotionRecord(**emotion_data)
            session.add(emotion_record)
            session.commit()
            session.refresh(emotion_record)
            logger.info(f"Emoción registrada: {emotion_record.emotion_detected}")
            return emotion_record
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Error al registrar emoción: {e}")
            return None
        finally:
            self.close_session(session)
    
    def get_emotions_by_session(self, session_id: str) -> List[EmotionRecord]:
        """
        Obtiene todas las emociones detectadas en una sesión.
        
        Args:
            session_id (str): ID de la sesión
            
        Returns:
            List[EmotionRecord]: Lista de emociones
        """
        session = self.get_session()
        try:
            return session.query(EmotionRecord).filter(
                EmotionRecord.class_session_id == session_id
            ).all()
        except SQLAlchemyError as e:
            logger.error(f"Error al obtener emociones: {e}")
            return []
        finally:
            self.close_session(session)
    
    # Métodos para reportes
    def get_attendance_report(self, session_id: str) -> Dict:
        """
        Genera un reporte de asistencia para una sesión.
        
        Args:
            session_id (str): ID de la sesión
            
        Returns:
            Dict: Reporte de asistencia
        """
        session = self.get_session()
        try:
            # Obtener sesión
            class_session = session.query(ClassSession).filter(
                ClassSession.id == session_id
            ).first()
            
            if not class_session:
                return {}
            
            # Obtener asistencias
            attendances = session.query(Attendance).filter(
                Attendance.class_session_id == session_id
            ).all()
            
            # Obtener estudiantes registrados
            total_students = session.query(Student).filter(Student.is_active == True).count()
            
            # Calcular estadísticas
            attendance_count = len(attendances)
            attendance_rate = (attendance_count / total_students * 100) if total_students > 0 else 0
            
            return {
                'session_info': {
                    'id': class_session.id,
                    'name': class_session.session_name,
                    'course_code': class_session.course_code,
                    'instructor': class_session.instructor_name,
                    'start_time': class_session.start_time,
                    'end_time': class_session.end_time
                },
                'attendance_stats': {
                    'total_students': total_students,
                    'attendance_count': attendance_count,
                    'attendance_rate': round(attendance_rate, 2),
                    'absent_count': total_students - attendance_count
                },
                'attendances': [
                    {
                        'student_id': att.student_id,
                        'student_name': att.student.full_name if att.student else 'Desconocido',
                        'attendance_time': att.attendance_time,
                        'confidence_score': att.confidence_score
                    }
                    for att in attendances
                ]
            }
            
        except SQLAlchemyError as e:
            logger.error(f"Error al generar reporte de asistencia: {e}")
            return {}
        finally:
            self.close_session(session)
    
    def get_emotion_report(self, session_id: str) -> Dict:
        """
        Genera un reporte de emociones para una sesión.
        
        Args:
            session_id (str): ID de la sesión
            
        Returns:
            Dict: Reporte de emociones
        """
        session = self.get_session()
        try:
            # Obtener emociones
            emotions = session.query(EmotionRecord).filter(
                EmotionRecord.class_session_id == session_id
            ).all()
            
            if not emotions:
                return {}
            
            # Calcular estadísticas
            emotion_counts = {}
            total_confidence = 0
            
            for emotion in emotions:
                emotion_name = emotion.emotion_detected
                if emotion_name not in emotion_counts:
                    emotion_counts[emotion_name] = {'count': 0, 'total_confidence': 0}
                
                emotion_counts[emotion_name]['count'] += 1
                emotion_counts[emotion_name]['total_confidence'] += emotion.confidence_score
                total_confidence += emotion.confidence_score
            
            # Calcular promedios
            total_detections = len(emotions)
            emotion_stats = {}
            
            for emotion, data in emotion_counts.items():
                emotion_stats[emotion] = {
                    'count': data['count'],
                    'percentage': round((data['count'] / total_detections) * 100, 2),
                    'average_confidence': round(data['total_confidence'] / data['count'], 3)
                }
            
            return {
                'total_detections': total_detections,
                'emotion_distribution': emotion_stats,
                'average_confidence': round(total_confidence / total_detections, 3),
                'emotions': [
                    {
                        'student_id': emotion.student_id,
                        'student_name': emotion.student.full_name if emotion.student else 'Desconocido',
                        'emotion': emotion.emotion_detected,
                        'confidence': emotion.confidence_score,
                        'detection_time': emotion.detection_time
                    }
                    for emotion in emotions
                ]
            }
            
        except SQLAlchemyError as e:
            logger.error(f"Error al generar reporte de emociones: {e}")
            return {}
        finally:
            self.close_session(session)
    
    def log_system_event(self, level: str, module: str, message: str, additional_data: Dict = None) -> None:
        """
        Registra un evento del sistema en la base de datos.
        
        Args:
            level (str): Nivel del log (INFO, WARNING, ERROR, DEBUG)
            module (str): Módulo que genera el log
            message (str): Mensaje del log
            additional_data (Dict): Datos adicionales
        """
        session = self.get_session()
        try:
            log_entry = SystemLog(
                log_level=level,
                module=module,
                message=message,
                additional_data=json.dumps(additional_data) if additional_data else None
            )
            session.add(log_entry)
            session.commit()
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Error al registrar log del sistema: {e}")
        finally:
            self.close_session(session)
    
    # Métodos para emociones faciales
    def record_facial_emotion(self, emotion_data: Dict) -> Optional[FacialEmotionRecord]:
        """
        Registra una emoción facial detectada.
        
        Args:
            emotion_data (Dict): Datos de la emoción facial
                - student_id (str, optional): ID del estudiante si se reconoce
                - emotion_detected (str): Emoción dominante detectada
                - confidence_score (float): Confianza de la emoción
                - all_emotions (str, optional): JSON con todas las emociones
                - face_location (str, optional): JSON con ubicación de la cara
                - image_path (str, optional): Ruta de la imagen guardada
                - image_base64 (str, optional): Imagen en base64
                - notes (str, optional): Notas adicionales
            
        Returns:
            Optional[FacialEmotionRecord]: Registro de emoción facial o None si hay error
        """
        session = self.get_session()
        try:
            # Convertir diccionarios a JSON si es necesario
            if 'all_emotions' in emotion_data and isinstance(emotion_data['all_emotions'], dict):
                emotion_data['all_emotions'] = json.dumps(emotion_data['all_emotions'])
            
            if 'face_location' in emotion_data and isinstance(emotion_data['face_location'], (list, tuple, dict)):
                emotion_data['face_location'] = json.dumps(emotion_data['face_location'])
            
            facial_emotion_record = FacialEmotionRecord(**emotion_data)
            session.add(facial_emotion_record)
            session.commit()
            session.refresh(facial_emotion_record)
            logger.info(f"Emoción facial registrada: {facial_emotion_record.emotion_detected}")
            return facial_emotion_record
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Error al registrar emoción facial: {e}")
            return None
        finally:
            self.close_session(session)
    
    def record_cnn_emotion(self, emotion_data: Dict) -> Optional[CnnEmotionRecord]:
        """
        Registra una emoción detectada con modelo CNN ResNet50.
        
        Args:
            emotion_data (Dict): Datos de la emoción CNN
                - student_id (str, optional): ID del estudiante si se reconoce
                - emotion_detected (str): Emoción dominante detectada
                - confidence_score (float): Confianza de la emoción
                - all_emotions (str, optional): JSON con todas las emociones
                - face_box (str, optional): JSON con ubicación de la cara (x, y, w, h)
                - image_path (str, optional): Ruta de la imagen guardada
                - image_base64 (str, optional): Imagen en base64
                - model_version (str, optional): Versión del modelo usado
                - notes (str, optional): Notas adicionales
            
        Returns:
            Optional[CnnEmotionRecord]: Registro de emoción CNN o None si hay error
        """
        session = self.get_session()
        try:
            # Convertir diccionarios a JSON si es necesario
            if 'all_emotions' in emotion_data and isinstance(emotion_data['all_emotions'], dict):
                emotion_data['all_emotions'] = json.dumps(emotion_data['all_emotions'])
            
            if 'face_box' in emotion_data and isinstance(emotion_data['face_box'], dict):
                emotion_data['face_box'] = json.dumps(emotion_data['face_box'])
            
            cnn_emotion_record = CnnEmotionRecord(**emotion_data)
            session.add(cnn_emotion_record)
            session.commit()
            session.refresh(cnn_emotion_record)
            logger.info(f"Emoción CNN registrada: {cnn_emotion_record.emotion_detected}")
            return cnn_emotion_record
        except SQLAlchemyError as e:
            session.rollback()
            logger.error(f"Error al registrar emoción CNN: {e}")
            return None
        finally:
            self.close_session(session)
    
    def get_facial_emotions(self, student_id: str = None, limit: int = 100, offset: int = 0) -> List[FacialEmotionRecord]:
        """
        Obtiene registros de emociones faciales.
        
        Args:
            student_id (str, optional): Filtrar por ID de estudiante
            limit (int): Límite de resultados
            offset (int): Desplazamiento para paginación
            
        Returns:
            List[FacialEmotionRecord]: Lista de emociones faciales
        """
        session = self.get_session()
        try:
            query = session.query(FacialEmotionRecord)
            
            if student_id:
                query = query.filter(FacialEmotionRecord.student_id == student_id)
            
            return query.order_by(FacialEmotionRecord.detection_time.desc()).limit(limit).offset(offset).all()
        except SQLAlchemyError as e:
            logger.error(f"Error al obtener emociones faciales: {e}")
            return []
        finally:
            self.close_session(session)
    
    def get_facial_emotion_by_id(self, emotion_id: str) -> Optional[FacialEmotionRecord]:
        """
        Obtiene un registro de emoción facial por ID.
        
        Args:
            emotion_id (str): ID del registro
            
        Returns:
            Optional[FacialEmotionRecord]: Registro de emoción facial o None
        """
        session = self.get_session()
        try:
            return session.query(FacialEmotionRecord).filter(
                FacialEmotionRecord.id == emotion_id
            ).first()
        except SQLAlchemyError as e:
            logger.error(f"Error al obtener emoción facial: {e}")
            return None
        finally:
            self.close_session(session)
