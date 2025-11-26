"""
Sistema de Visión Computacional para Laptop
Versión optimizada para cámara integrada de laptop.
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
from config_laptop import Config
from database.database_manager import DatabaseManager
from models.emotion_detection import EmotionDetectionModel
from models.face_recognition import FaceRecognitionModel
from reports.report_generator import ReportGenerator
from utils.camera_manager import CameraManager
from utils.data_validator import DataValidator
from utils.logger_config import (get_logger, log_system_start, log_system_stop,
                                 setup_logging)


class LaptopAttendanceSystem:
    """
    Sistema de asistencia optimizado para laptop con cámara integrada.
    """
    
    def __init__(self):
        """
        Inicializa el sistema para laptop.
        """
        # Configurar logging
        setup_logging()
        self.logger = get_logger('laptop_system')
        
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
        
        # Configuración optimizada para laptop
        self.attendance_timeout = Config.ATTENDANCE_TIMEOUT
        self.emotion_interval = Config.EMOTION_DETECTION_INTERVAL
        
        self.logger.info("Sistema de laptop inicializado")
    
    def initialize_components(self) -> bool:
        """
        Inicializa todos los componentes del sistema.
        
        Returns:
            bool: True si se inicializaron exitosamente
        """
        try:
            self.logger.info("Inicializando componentes para laptop...")
            
            # Inicializar cámara (cámara integrada de laptop)
            self.camera_manager = CameraManager(
                camera_index=Config.CAMERA_INDEX,
                width=Config.CAMERA_WIDTH,
                height=Config.CAMERA_HEIGHT
            )
            
            if not self.camera_manager.initialize_camera():
                self.logger.error("No se pudo inicializar la cámara de la laptop")
                return False
            
            # Inicializar modelos optimizados para laptop
            self.face_recognition = FaceRecognitionModel()
            self.emotion_detection = EmotionDetectionModel()
            
            # Inicializar base de datos SQLite (no requiere PostgreSQL)
            self.db_manager = DatabaseManager(Config.DATABASE_URL)
            
            # Inicializar generador de reportes
            self.report_generator = ReportGenerator(self.db_manager)
            
            self.logger.info("Todos los componentes inicializados exitosamente para laptop")
            return True
            
        except Exception as e:
            self.logger.error(f"Error al inicializar componentes: {e}")
            return False
    
    def create_demo_session(self) -> Optional[str]:
        """
        Crea una sesión de demostración para laptop.
        
        Returns:
            Optional[str]: ID de la sesión creada
        """
        try:
            session_data = {
                'session_name': 'Sesión de Demostración - Laptop',
                'course_code': 'DEMO001',
                'instructor_name': 'Usuario Laptop',
                'classroom': 'Laptop Local',
                'start_time': datetime.now(),
                'is_active': True
            }
            
            session = self.db_manager.create_class_session(session_data)
            if session:
                self.current_session = session
                self.logger.info(f"Sesión de demostración creada: {session.id}")
                return session.id
            else:
                self.logger.error("No se pudo crear la sesión de demostración")
                return None
                
        except Exception as e:
            self.logger.error(f"Error al crear sesión de demostración: {e}")
            return None
    
    def add_demo_student(self) -> bool:
        """
        Añade un estudiante de demostración.
        
        Returns:
            bool: True si se añadió exitosamente
        """
        try:
            student_data = {
                'student_code': 'DEMO001',
                'first_name': 'Estudiante',
                'last_name': 'Demo',
                'email': 'demo@universidad.edu',
                'career': 'Ingeniería de Sistemas',
                'semester': 5
            }
            
            student = self.db_manager.create_student(student_data)
            if student:
                self.logger.info(f"Estudiante demo añadido: {student.student_code}")
                return True
            else:
                self.logger.error("No se pudo crear el estudiante demo")
                return False
                
        except Exception as e:
            self.logger.error(f"Error al añadir estudiante demo: {e}")
            return False
    
    def process_frame(self, frame: np.ndarray) -> Dict:
        """
        Procesa un frame de video de la cámara de laptop.
        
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
            
            # Reconocimiento facial optimizado para laptop
            recognized_faces = self.face_recognition.recognize_faces(frame)
            results['faces_recognized'] = recognized_faces
            
            # Detección de emociones simplificada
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
                    
                    attendance = self.db_manager.record_attendance(attendance_data)
                    if attendance:
                        self.last_attendance_check[student_id] = current_time
                        self.logger.info(f"Asistencia registrada: {face['student_name']}")
                        
        except Exception as e:
            self.logger.error(f"Error al procesar asistencias: {e}")
    
    def _process_emotions(self, emotions: List[Dict]) -> None:
        """
        Procesa las emociones detectadas.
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
                    
                    emotion_record = self.db_manager.record_emotion(emotion_data)
                    if emotion_record:
                        self.last_emotion_check['last_time'] = current_time
                        self.logger.info(f"Emoción registrada: {emotion['dominant_emotion']}")
                        
        except Exception as e:
            self.logger.error(f"Error al procesar emociones: {e}")
    
    def draw_annotations(self, frame: np.ndarray, results: Dict) -> np.ndarray:
        """
        Dibuja anotaciones en el frame de la cámara de laptop.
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
            
            # Instrucciones para laptop
            instructions = "Presiona 'q' para salir, 'r' para reportes"
            cv2.putText(annotated_frame, instructions, (10, annotated_frame.shape[0] - 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            return annotated_frame
            
        except Exception as e:
            self.logger.error(f"Error al dibujar anotaciones: {e}")
            return frame
    
    def run_laptop_demo(self) -> None:
        """
        Ejecuta la demostración en laptop.
        """
        try:
            self.logger.info("Iniciando demostración para laptop...")
            
            if not self.initialize_components():
                self.logger.error("No se pudieron inicializar los componentes")
                return
            
            # Crear sesión de demostración
            session_id = self.create_demo_session()
            if not session_id:
                self.logger.error("No se pudo crear la sesión de demostración")
                return
            
            # Añadir estudiante demo
            self.add_demo_student()
            
            self.is_running = True
            self.logger.info("Sistema iniciado. Presiona 'q' para salir, 'r' para generar reporte")
            
            print("=" * 60)
            print("🎥 SISTEMA DE ASISTENCIA - CÁMARA DE LAPTOP")
            print("=" * 60)
            print("Controles:")
            print("  q - Salir del sistema")
            print("  r - Generar reportes")
            print("  s - Detener sesión")
            print("=" * 60)
            
            while self.is_running:
                # Leer frame de la cámara de laptop
                frame = self.camera_manager.read_frame()
                if frame is None:
                    continue
                
                # Procesar frame
                results = self.process_frame(frame)
                
                # Dibujar anotaciones
                annotated_frame = self.draw_annotations(frame, results)
                
                # Mostrar frame
                cv2.imshow('Sistema de Asistencia - Laptop', annotated_frame)
                
                # Manejar teclas
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    self.is_running = False
                elif key == ord('r'):
                    self.generate_reports()
                elif key == ord('s'):
                    self.stop_session()
            
            # Limpiar
            cv2.destroyAllWindows()
            self.camera_manager.release_camera()
            
        except Exception as e:
            self.logger.error(f"Error en demostración de laptop: {e}")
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
            
            # Generar reporte completo
            comprehensive_report = self.report_generator.generate_comprehensive_report(
                self.current_session.id, 'pdf'
            )
            if comprehensive_report:
                self.logger.info(f"Reporte completo generado: {comprehensive_report}")
                print(f"✅ Reporte generado: {comprehensive_report}")
                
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
                print("✅ Sesión detenida")
            else:
                self.logger.warning("No hay sesión activa para detener")
                
        except Exception as e:
            self.logger.error(f"Error al detener sesión: {e}")

def main():
    """
    Función principal para laptop.
    """
    parser = argparse.ArgumentParser(description='Sistema de Asistencia para Laptop')
    parser.add_argument('--demo', action='store_true', help='Ejecutar demostración')
    
    args = parser.parse_args()
    
    # Registrar inicio del sistema
    log_system_start()
    
    try:
        # Crear sistema para laptop
        system = LaptopAttendanceSystem()
        
        if args.demo or len(sys.argv) == 1:
            # Ejecutar demostración
            system.run_laptop_demo()
        else:
            print("Usa --demo para ejecutar la demostración")
    
    except KeyboardInterrupt:
        print("\nSistema interrumpido por el usuario")
    except Exception as e:
        print(f"Error fatal: {e}")
        sys.exit(1)
    finally:
        log_system_stop()

if __name__ == "__main__":
    main()
