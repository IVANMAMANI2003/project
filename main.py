"""
Sistema de Visión Computacional para Control de Asistencia y Detección de Emociones
Punto de entrada principal del sistema.
"""

import argparse
import logging
import os
import sys
import time
from datetime import datetime
from typing import Dict, List, Optional

import cv2
import numpy as np

# Importar módulos del sistema
from config import Config
from database.database_manager import DatabaseManager
from models.emotion_detection import EmotionDetectionModel
from models.face_recognition import FaceRecognitionModel
from reports.report_generator import ReportGenerator
from utils.camera_manager import CameraManager
from utils.data_validator import DataValidator
from utils.logger_config import (get_logger, log_system_start, log_system_stop,
                                 setup_logging)


class AttendanceEmotionSystem:
    """
    Sistema principal de asistencia y detección de emociones.
    """
    
    def __init__(self):
        """
        Inicializa el sistema principal.
        """
        # Configurar logging
        setup_logging()
        self.logger = get_logger('main')
        
        # Inicializar componentes
        self.camera_manager = None
        self.face_recognition = None
        self.emotion_detection = None
        self.db_manager = None
        self.report_generator = None
        self.data_validator = DataValidator()
        
        # Estado del sistema
        self.is_running = False
        self.current_session = None
        self.last_attendance_check = {}
        self.last_emotion_check = {}
        
        # Configuración
        self.attendance_timeout = Config.ATTENDANCE_TIMEOUT
        self.emotion_interval = Config.EMOTION_DETECTION_INTERVAL
        
        self.logger.info("Sistema de asistencia y emociones inicializado")
    
    def initialize_components(self) -> bool:
        """
        Inicializa todos los componentes del sistema.
        
        Returns:
            bool: True si se inicializaron exitosamente
        """
        try:
            self.logger.info("Inicializando componentes del sistema...")
            
            # Inicializar cámara
            self.camera_manager = CameraManager()
            if not self.camera_manager.initialize_camera():
                self.logger.error("No se pudo inicializar la cámara")
                return False
            
            # Inicializar modelos
            self.face_recognition = FaceRecognitionModel()
            self.emotion_detection = EmotionDetectionModel()
            
            # Inicializar base de datos
            self.db_manager = DatabaseManager()
            
            # Inicializar generador de reportes
            self.report_generator = ReportGenerator(self.db_manager)
            
            self.logger.info("Todos los componentes inicializados exitosamente")
            return True
            
        except Exception as e:
            self.logger.error(f"Error al inicializar componentes: {e}")
            return False
    
    def create_class_session(self, session_name: str, course_code: str, 
                           instructor_name: str, classroom: str = None) -> Optional[str]:
        """
        Crea una nueva sesión de clase.
        
        Args:
            session_name (str): Nombre de la sesión
            course_code (str): Código del curso
            instructor_name (str): Nombre del instructor
            classroom (str): Aula (opcional)
            
        Returns:
            Optional[str]: ID de la sesión creada o None si hay error
        """
        try:
            session_data = {
                'session_name': session_name,
                'course_code': course_code,
                'instructor_name': instructor_name,
                'classroom': classroom,
                'start_time': datetime.now(),
                'is_active': True
            }
            
            # Validar datos
            validation_result = self.data_validator.validate_class_session_data(session_data)
            if not validation_result['is_valid']:
                self.logger.error(f"Datos de sesión inválidos: {validation_result['errors']}")
                return None
            
            # Crear sesión en la base de datos
            session = self.db_manager.create_class_session(session_data)
            if session:
                self.current_session = session
                self.logger.info(f"Sesión de clase creada: {session.id}")
                return session.id
            else:
                self.logger.error("No se pudo crear la sesión de clase")
                return None
                
        except Exception as e:
            self.logger.error(f"Error al crear sesión de clase: {e}")
            return None
    
    def add_student(self, student_code: str, first_name: str, last_name: str,
                   email: str = None, phone: str = None, career: str = None,
                   semester: int = None, image_path: str = None) -> bool:
        """
        Añade un nuevo estudiante al sistema.
        
        Args:
            student_code (str): Código del estudiante
            first_name (str): Nombre
            last_name (str): Apellido
            email (str): Email (opcional)
            phone (str): Teléfono (opcional)
            career (str): Carrera (opcional)
            semester (int): Semestre (opcional)
            image_path (str): Ruta de la imagen (opcional)
            
        Returns:
            bool: True si se añadió exitosamente
        """
        try:
            student_data = {
                'student_code': student_code,
                'first_name': first_name,
                'last_name': last_name,
                'email': email,
                'phone': phone,
                'career': career,
                'semester': semester
            }
            
            # Validar datos
            validation_result = self.data_validator.validate_student_data(student_data)
            if not validation_result['is_valid']:
                self.logger.error(f"Datos de estudiante inválidos: {validation_result['errors']}")
                return False
            
            # Crear estudiante en la base de datos
            student = self.db_manager.create_student(student_data)
            if not student:
                self.logger.error("No se pudo crear el estudiante en la base de datos")
                return False
            
            # Añadir cara al sistema de reconocimiento si se proporciona imagen
            if image_path and os.path.exists(image_path):
                success = self.face_recognition.add_student_face(
                    student.id, f"{first_name} {last_name}", image_path
                )
                if not success:
                    self.logger.warning(f"No se pudo añadir la cara del estudiante {student_code}")
            
            self.logger.info(f"Estudiante añadido exitosamente: {student_code}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error al añadir estudiante: {e}")
            return False
    
    def process_frame(self, frame: np.ndarray) -> Dict:
        """
        Procesa un frame de video para reconocimiento y detección de emociones.
        
        Args:
            frame (np.ndarray): Frame de video
            
        Returns:
            Dict: Resultados del procesamiento
        """
        try:
            results = {
                'faces_recognized': [],
                'emotions_detected': [],
                'timestamp': datetime.now()
            }
            
            # Reconocimiento facial
            recognized_faces = self.face_recognition.recognize_faces(frame)
            results['faces_recognized'] = recognized_faces
            
            # Detección de emociones
            face_locations = [face['face_location'] for face in recognized_faces]
            emotions = self.emotion_detection.detect_emotions_in_frame(frame, face_locations)
            results['emotions_detected'] = emotions
            
            # Procesar asistencias
            self._process_attendances(recognized_faces)
            
            # Procesar emociones
            self._process_emotions(emotions)
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error al procesar frame: {e}")
            return {'faces_recognized': [], 'emotions_detected': [], 'timestamp': datetime.now()}
    
    def _process_attendances(self, recognized_faces: List[Dict]) -> None:
        """
        Procesa las asistencias detectadas.
        
        Args:
            recognized_faces (List[Dict]): Caras reconocidas
        """
        try:
            current_time = time.time()
            
            for face in recognized_faces:
                if face['student_id'] is None:
                    continue  # Cara no reconocida
                
                student_id = face['student_id']
                
                # Verificar timeout para evitar registros duplicados
                if student_id in self.last_attendance_check:
                    if current_time - self.last_attendance_check[student_id] < self.attendance_timeout:
                        continue
                
                # Registrar asistencia
                if self.current_session:
                    attendance_data = {
                        'student_id': student_id,
                        'class_session_id': self.current_session.id,
                        'attendance_time': datetime.now(),
                        'confidence_score': face['confidence'],
                        'is_verified': True
                    }
                    
                    # Validar datos
                    validation_result = self.data_validator.validate_attendance_data(attendance_data)
                    if validation_result['is_valid']:
                        attendance = self.db_manager.record_attendance(attendance_data)
                        if attendance:
                            self.last_attendance_check[student_id] = current_time
                            self.logger.info(f"Asistencia registrada: {face['student_name']}")
                    else:
                        self.logger.warning(f"Datos de asistencia inválidos: {validation_result['errors']}")
                        
        except Exception as e:
            self.logger.error(f"Error al procesar asistencias: {e}")
    
    def _process_emotions(self, emotions: List[Dict]) -> None:
        """
        Procesa las emociones detectadas.
        
        Args:
            emotions (List[Dict]): Emociones detectadas
        """
        try:
            current_time = time.time()
            
            for emotion in emotions:
                # Verificar intervalo para evitar registros excesivos
                if current_time - self.last_emotion_check.get('last_time', 0) < self.emotion_interval:
                    continue
                
                # Registrar emoción
                if self.current_session:
                    emotion_data = {
                        'class_session_id': self.current_session.id,
                        'emotion_detected': emotion['dominant_emotion'],
                        'confidence_score': emotion['emotion_confidence'],
                        'emotion_data': str(emotion['all_emotions']),
                        'face_location_data': str(emotion['face_location']),
                        'detection_time': datetime.now(),
                        'is_verified': True
                    }
                    
                    # Intentar asociar con estudiante si hay cara reconocida
                    # (Esto requeriría lógica adicional para mapear emociones con caras reconocidas)
                    
                    # Validar datos
                    validation_result = self.data_validator.validate_emotion_data(emotion_data)
                    if validation_result['is_valid']:
                        emotion_record = self.db_manager.record_emotion(emotion_data)
                        if emotion_record:
                            self.last_emotion_check['last_time'] = current_time
                            self.logger.info(f"Emoción registrada: {emotion['dominant_emotion']}")
                    else:
                        self.logger.warning(f"Datos de emoción inválidos: {validation_result['errors']}")
                        
        except Exception as e:
            self.logger.error(f"Error al procesar emociones: {e}")
    
    def draw_annotations(self, frame: np.ndarray, results: Dict) -> np.ndarray:
        """
        Dibuja anotaciones en el frame.
        
        Args:
            frame (np.ndarray): Frame original
            results (Dict): Resultados del procesamiento
            
        Returns:
            np.ndarray: Frame con anotaciones
        """
        try:
            annotated_frame = frame.copy()
            
            # Dibujar caras reconocidas
            for face in results['faces_recognized']:
                top, right, bottom, left = face['face_location']
                
                # Color según si es reconocida o no
                color = (0, 255, 0) if face['student_id'] else (0, 0, 255)
                
                # Dibujar rectángulo
                cv2.rectangle(annotated_frame, (left, top), (right, bottom), color, 2)
                
                # Dibujar etiqueta
                label = f"{face['student_name']} ({face['confidence']:.2f})"
                cv2.putText(annotated_frame, label, (left, top - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
            
            # Dibujar emociones
            for emotion in results['emotions_detected']:
                top, right, bottom, left = emotion['face_location']
                
                # Etiqueta de emoción
                emotion_label = f"{emotion['dominant_emotion']} ({emotion['emotion_confidence']:.2f})"
                cv2.putText(annotated_frame, emotion_label, (left, bottom + 20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
            
            # Información de la sesión
            if self.current_session:
                session_info = f"Sesión: {self.current_session.session_name}"
                cv2.putText(annotated_frame, session_info, (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Contador de estudiantes
            student_count = self.face_recognition.get_student_count()
            count_info = f"Estudiantes registrados: {student_count}"
            cv2.putText(annotated_frame, count_info, (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            return annotated_frame
            
        except Exception as e:
            self.logger.error(f"Error al dibujar anotaciones: {e}")
            return frame
    
    def run_interactive_mode(self) -> None:
        """
        Ejecuta el sistema en modo interactivo.
        """
        try:
            self.logger.info("Iniciando modo interactivo...")
            
            if not self.initialize_components():
                self.logger.error("No se pudieron inicializar los componentes")
                return
            
            # Crear sesión de prueba
            session_id = self.create_class_session(
                "Sesión de Prueba",
                "CS101",
                "Dr. Ejemplo",
                "Aula 101"
            )
            
            if not session_id:
                self.logger.error("No se pudo crear la sesión de prueba")
                return
            
            self.is_running = True
            self.logger.info("Sistema iniciado. Presiona 'q' para salir, 'r' para generar reporte")
            
            while self.is_running:
                # Leer frame
                frame = self.camera_manager.read_frame()
                if frame is None:
                    continue
                
                # Procesar frame
                results = self.process_frame(frame)
                
                # Dibujar anotaciones
                annotated_frame = self.draw_annotations(frame, results)
                
                # Mostrar frame
                cv2.imshow('Sistema de Asistencia y Emociones', annotated_frame)
                
                # Manejar teclas
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    self.is_running = False
                elif key == ord('r'):
                    self.generate_reports()
                elif key == ord('s'):
                    self.stop_session()
                elif key == ord('n'):
                    self.create_new_session()
            
            # Limpiar
            cv2.destroyAllWindows()
            self.camera_manager.release_camera()
            
        except Exception as e:
            self.logger.error(f"Error en modo interactivo: {e}")
        finally:
            self.is_running = False
    
    def generate_reports(self) -> None:
        """
        Genera reportes de la sesión actual.
        """
        try:
            if not self.current_session:
                self.logger.warning("No hay sesión activa para generar reportes")
                return
            
            self.logger.info("Generando reportes...")
            
            # Generar reporte de asistencia
            attendance_report = self.report_generator.generate_attendance_report(
                self.current_session.id, 'pdf'
            )
            if attendance_report:
                self.logger.info(f"Reporte de asistencia generado: {attendance_report}")
            
            # Generar reporte de emociones
            emotion_report = self.report_generator.generate_emotion_report(
                self.current_session.id, 'pdf'
            )
            if emotion_report:
                self.logger.info(f"Reporte de emociones generado: {emotion_report}")
            
            # Generar reporte completo
            comprehensive_report = self.report_generator.generate_comprehensive_report(
                self.current_session.id, 'pdf'
            )
            if comprehensive_report:
                self.logger.info(f"Reporte completo generado: {comprehensive_report}")
                
        except Exception as e:
            self.logger.error(f"Error al generar reportes: {e}")
    
    def stop_session(self) -> None:
        """
        Detiene la sesión actual.
        """
        try:
            if self.current_session:
                # Actualizar hora de fin
                self.db_manager.update_student(
                    self.current_session.id,
                    {'end_time': datetime.now(), 'is_active': False}
                )
                self.logger.info(f"Sesión detenida: {self.current_session.session_name}")
                self.current_session = None
            else:
                self.logger.warning("No hay sesión activa para detener")
                
        except Exception as e:
            self.logger.error(f"Error al detener sesión: {e}")
    
    def create_new_session(self) -> None:
        """
        Crea una nueva sesión.
        """
        try:
            # Detener sesión actual si existe
            if self.current_session:
                self.stop_session()
            
            # Crear nueva sesión
            session_name = input("Nombre de la sesión: ")
            course_code = input("Código del curso: ")
            instructor_name = input("Nombre del instructor: ")
            classroom = input("Aula (opcional): ") or None
            
            session_id = self.create_class_session(session_name, course_code, instructor_name, classroom)
            if session_id:
                self.logger.info("Nueva sesión creada exitosamente")
            else:
                self.logger.error("No se pudo crear la nueva sesión")
                
        except Exception as e:
            self.logger.error(f"Error al crear nueva sesión: {e}")

def main():
    """
    Función principal del sistema.
    """
    parser = argparse.ArgumentParser(description='Sistema de Visión Computacional para Asistencia y Emociones')
    parser.add_argument('--mode', choices=['interactive', 'demo'], default='interactive',
                       help='Modo de ejecución del sistema')
    parser.add_argument('--add-student', nargs=4, metavar=('CODE', 'NAME', 'LASTNAME', 'IMAGE'),
                       help='Añadir estudiante al sistema')
    parser.add_argument('--generate-report', metavar='SESSION_ID',
                       help='Generar reporte para una sesión específica')
    
    args = parser.parse_args()
    
    # Registrar inicio del sistema
    log_system_start()
    
    try:
        # Crear sistema
        system = AttendanceEmotionSystem()
        
        if args.add_student:
            # Modo para añadir estudiante
            code, name, lastname, image = args.add_student
            success = system.add_student(code, name, lastname, image_path=image)
            if success:
                print(f"Estudiante {code} añadido exitosamente")
            else:
                print(f"Error al añadir estudiante {code}")
                sys.exit(1)
        
        elif args.generate_report:
            # Modo para generar reporte
            system.initialize_components()
            system.report_generator.generate_comprehensive_report(args.generate_report)
            print(f"Reporte generado para sesión {args.generate_report}")
        
        else:
            # Modo interactivo o demo
            if args.mode == 'interactive':
                system.run_interactive_mode()
            else:
                print("Modo demo no implementado aún")
    
    except KeyboardInterrupt:
        print("\nSistema interrumpido por el usuario")
    except Exception as e:
        print(f"Error fatal: {e}")
        sys.exit(1)
    finally:
        log_system_stop()

if __name__ == "__main__":
    main()
