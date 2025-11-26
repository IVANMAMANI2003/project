"""
Generador de reportes en formato CSV.
"""

import csv
import logging
import os
from datetime import datetime
from typing import Dict, List

logger = logging.getLogger(__name__)

class CSVReporter:
    """
    Generador de reportes en formato CSV.
    """
    
    def __init__(self):
        """
        Inicializa el generador de reportes CSV.
        """
        logger.info("Generador de reportes CSV inicializado")
    
    def generate_attendance_report(self, data: Dict, filepath: str) -> bool:
        """
        Genera un reporte de asistencia en CSV.
        
        Args:
            data (Dict): Datos del reporte de asistencia
            filepath (str): Ruta del archivo a generar
            
        Returns:
            bool: True si se generó exitosamente
        """
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Encabezado del reporte
                writer.writerow(['REPORTE DE ASISTENCIA'])
                writer.writerow(['Generado el:', datetime.now().strftime('%d/%m/%Y %H:%M:%S')])
                writer.writerow([])
                
                # Información de la sesión
                session_info = data.get('session_info', {})
                writer.writerow(['INFORMACIÓN DE LA SESIÓN'])
                writer.writerow(['Nombre de la Sesión:', session_info.get('name', 'N/A')])
                writer.writerow(['Código del Curso:', session_info.get('course_code', 'N/A')])
                writer.writerow(['Instructor:', session_info.get('instructor', 'N/A')])
                writer.writerow(['Aula:', session_info.get('classroom', 'N/A')])
                writer.writerow(['Hora de Inicio:', session_info.get('start_time', 'N/A')])
                writer.writerow(['Hora de Fin:', session_info.get('end_time', 'N/A')])
                writer.writerow([])
                
                # Estadísticas de asistencia
                attendance_stats = data.get('attendance_stats', {})
                writer.writerow(['ESTADÍSTICAS DE ASISTENCIA'])
                writer.writerow(['Total de Estudiantes:', attendance_stats.get('total_students', 0)])
                writer.writerow(['Estudiantes Presentes:', attendance_stats.get('attendance_count', 0)])
                writer.writerow(['Estudiantes Ausentes:', attendance_stats.get('absent_count', 0)])
                writer.writerow(['Porcentaje de Asistencia:', f"{attendance_stats.get('attendance_rate', 0)}%"])
                writer.writerow([])
                
                # Lista de asistencias
                attendances = data.get('attendances', [])
                if attendances:
                    writer.writerow(['LISTA DE ASISTENCIAS'])
                    writer.writerow(['Estudiante', 'Hora de Asistencia', 'Confianza'])
                    
                    for att in attendances:
                        writer.writerow([
                            att.get('student_name', 'N/A'),
                            att.get('attendance_time', 'N/A'),
                            f"{att.get('confidence_score', 0):.2f}" if att.get('confidence_score') else 'N/A'
                        ])
            
            logger.info(f"Reporte de asistencia CSV generado: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error al generar reporte de asistencia CSV: {e}")
            return False
    
    def generate_emotion_report(self, data: Dict, filepath: str) -> bool:
        """
        Genera un reporte de emociones en CSV.
        
        Args:
            data (Dict): Datos del reporte de emociones
            filepath (str): Ruta del archivo a generar
            
        Returns:
            bool: True si se generó exitosamente
        """
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Encabezado del reporte
                writer.writerow(['REPORTE DE EMOCIONES'])
                writer.writerow(['Generado el:', datetime.now().strftime('%d/%m/%Y %H:%M:%S')])
                writer.writerow([])
                
                # Estadísticas generales
                writer.writerow(['ESTADÍSTICAS GENERALES'])
                writer.writerow(['Total de Detecciones:', data.get('total_detections', 0)])
                writer.writerow(['Confianza Promedio:', f"{data.get('average_confidence', 0):.3f}"])
                writer.writerow([])
                
                # Distribución de emociones
                emotion_distribution = data.get('emotion_distribution', {})
                if emotion_distribution:
                    writer.writerow(['DISTRIBUCIÓN DE EMOCIONES'])
                    writer.writerow(['Emoción', 'Cantidad', 'Porcentaje', 'Confianza Promedio'])
                    
                    for emotion, stats in emotion_distribution.items():
                        writer.writerow([
                            emotion.title(),
                            stats.get('count', 0),
                            f"{stats.get('percentage', 0):.1f}%",
                            f"{stats.get('average_confidence', 0):.3f}"
                        ])
                    writer.writerow([])
                
                # Lista detallada de emociones
                emotions = data.get('emotions', [])
                if emotions:
                    writer.writerow(['DETALLE DE EMOCIONES DETECTADAS'])
                    writer.writerow(['Estudiante', 'Emoción', 'Confianza', 'Hora de Detección'])
                    
                    for emotion in emotions:
                        writer.writerow([
                            emotion.get('student_name', 'Desconocido'),
                            emotion.get('emotion', 'N/A'),
                            f"{emotion.get('confidence', 0):.3f}",
                            emotion.get('detection_time', 'N/A')
                        ])
            
            logger.info(f"Reporte de emociones CSV generado: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error al generar reporte de emociones CSV: {e}")
            return False
    
    def generate_comprehensive_report(self, data: Dict, filepath: str) -> bool:
        """
        Genera un reporte completo en CSV.
        
        Args:
            data (Dict): Datos del reporte completo
            filepath (str): Ruta del archivo a generar
            
        Returns:
            bool: True si se generó exitosamente
        """
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Encabezado del reporte
                writer.writerow(['REPORTE COMPLETO DE SESIÓN'])
                writer.writerow(['Generado el:', datetime.now().strftime('%d/%m/%Y %H:%M:%S')])
                writer.writerow([])
                
                # Información general
                writer.writerow(['INFORMACIÓN GENERAL'])
                writer.writerow(['Fecha de generación:', datetime.now().strftime('%d/%m/%Y %H:%M:%S')])
                writer.writerow([])
                
                # Reporte de asistencia
                attendance_data = data.get('attendance', {})
                if attendance_data:
                    writer.writerow(['ASISTENCIA'])
                    session_info = attendance_data.get('session_info', {})
                    writer.writerow(['Sesión:', session_info.get('name', 'N/A')])
                    writer.writerow(['Curso:', session_info.get('course_code', 'N/A')])
                    writer.writerow(['Instructor:', session_info.get('instructor', 'N/A')])
                    
                    attendance_stats = attendance_data.get('attendance_stats', {})
                    writer.writerow(['Asistencia:', f"{attendance_stats.get('attendance_count', 0)}/{attendance_stats.get('total_students', 0)} ({attendance_stats.get('attendance_rate', 0):.1f}%)"])
                    writer.writerow([])
                
                # Reporte de emociones
                emotion_data = data.get('emotions', {})
                if emotion_data:
                    writer.writerow(['EMOCIONES'])
                    writer.writerow(['Total de detecciones:', emotion_data.get('total_detections', 0)])
                    writer.writerow(['Confianza promedio:', f"{emotion_data.get('average_confidence', 0):.3f}"])
                    
                    emotion_distribution = emotion_data.get('emotion_distribution', {})
                    if emotion_distribution:
                        writer.writerow(['Distribución de emociones:'])
                        for emotion, stats in emotion_distribution.items():
                            writer.writerow([f"  {emotion.title()}:", f"{stats.get('count', 0)} ({stats.get('percentage', 0):.1f}%)"])
                    writer.writerow([])
                
                # Datos combinados (asistencia + emociones)
                writer.writerow(['DATOS COMBINADOS'])
                writer.writerow(['Estudiante', 'Asistencia', 'Emoción Principal', 'Confianza Emoción', 'Hora'])
                
                # Combinar datos de asistencia y emociones
                attendance_dict = {}
                if attendance_data and 'attendances' in attendance_data:
                    for att in attendance_data['attendances']:
                        student_name = att.get('student_name', 'N/A')
                        attendance_dict[student_name] = {
                            'attendance_time': att.get('attendance_time', 'N/A'),
                            'confidence': att.get('confidence_score', 0)
                        }
                
                emotion_dict = {}
                if emotion_data and 'emotions' in emotion_data:
                    for emotion in emotion_data['emotions']:
                        student_name = emotion.get('student_name', 'Desconocido')
                        if student_name not in emotion_dict:
                            emotion_dict[student_name] = []
                        emotion_dict[student_name].append({
                            'emotion': emotion.get('emotion', 'N/A'),
                            'confidence': emotion.get('confidence', 0),
                            'detection_time': emotion.get('detection_time', 'N/A')
                        })
                
                # Crear lista combinada
                all_students = set(attendance_dict.keys()) | set(emotion_dict.keys())
                for student in all_students:
                    attendance_info = attendance_dict.get(student, {})
                    emotions_info = emotion_dict.get(student, [])
                    
                    # Emoción principal (la más frecuente o con mayor confianza)
                    main_emotion = 'N/A'
                    emotion_confidence = 0
                    emotion_time = 'N/A'
                    
                    if emotions_info:
                        # Encontrar la emoción con mayor confianza
                        best_emotion = max(emotions_info, key=lambda x: x['confidence'])
                        main_emotion = best_emotion['emotion']
                        emotion_confidence = best_emotion['confidence']
                        emotion_time = best_emotion['detection_time']
                    
                    writer.writerow([
                        student,
                        'Presente' if student in attendance_dict else 'Ausente',
                        main_emotion,
                        f"{emotion_confidence:.3f}",
                        emotion_time
                    ])
            
            logger.info(f"Reporte completo CSV generado: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error al generar reporte completo CSV: {e}")
            return False
    
    def generate_daily_summary(self, data: Dict, filepath: str) -> bool:
        """
        Genera un resumen diario en CSV.
        
        Args:
            data (Dict): Datos del resumen diario
            filepath (str): Ruta del archivo a generar
            
        Returns:
            bool: True si se generó exitosamente
        """
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Encabezado del reporte
                writer.writerow(['RESUMEN DIARIO'])
                writer.writerow(['Fecha:', data.get('date', 'N/A')])
                writer.writerow(['Total de sesiones:', data.get('total_sessions', 0)])
                writer.writerow(['Generado el:', datetime.now().strftime('%d/%m/%Y %H:%M:%S')])
                writer.writerow([])
                
                # Resumen por sesión
                sessions = data.get('sessions', [])
                for i, session in enumerate(sessions, 1):
                    writer.writerow([f'SESIÓN {i}'])
                    
                    session_info = session.get('session_info', {})
                    writer.writerow(['Nombre:', session_info.get('name', 'N/A')])
                    writer.writerow(['Curso:', session_info.get('course_code', 'N/A')])
                    writer.writerow(['Instructor:', session_info.get('instructor', 'N/A')])
                    
                    attendance_stats = session.get('attendance_stats', {})
                    if attendance_stats:
                        writer.writerow(['Asistencia:', f"{attendance_stats.get('attendance_count', 0)}/{attendance_stats.get('total_students', 0)}"])
                        writer.writerow(['Porcentaje:', f"{attendance_stats.get('attendance_rate', 0):.1f}%"])
                    
                    emotion_stats = session.get('emotion_stats', {})
                    if emotion_stats:
                        writer.writerow(['Emociones principales:'])
                        for emotion, stats in emotion_stats.items():
                            writer.writerow([f"  {emotion.title()}:", f"{stats.get('count', 0)} ({stats.get('percentage', 0):.1f}%)"])
                    
                    writer.writerow([])
                
                # Resumen general del día
                writer.writerow(['RESUMEN GENERAL DEL DÍA'])
                
                total_attendance = 0
                total_students = 0
                all_emotions = {}
                
                for session in sessions:
                    attendance_stats = session.get('attendance_stats', {})
                    if attendance_stats:
                        total_attendance += attendance_stats.get('attendance_count', 0)
                        total_students += attendance_stats.get('total_students', 0)
                    
                    emotion_stats = session.get('emotion_stats', {})
                    if emotion_stats:
                        for emotion, stats in emotion_stats.items():
                            if emotion not in all_emotions:
                                all_emotions[emotion] = {'count': 0, 'total_confidence': 0}
                            all_emotions[emotion]['count'] += stats.get('count', 0)
                            all_emotions[emotion]['total_confidence'] += stats.get('average_confidence', 0) * stats.get('count', 0)
                
                if total_students > 0:
                    overall_attendance_rate = (total_attendance / total_students) * 100
                    writer.writerow(['Asistencia general:', f"{total_attendance}/{total_students} ({overall_attendance_rate:.1f}%)"])
                
                if all_emotions:
                    writer.writerow(['Emociones más detectadas:'])
                    sorted_emotions = sorted(all_emotions.items(), key=lambda x: x[1]['count'], reverse=True)
                    for emotion, stats in sorted_emotions[:5]:  # Top 5
                        avg_confidence = stats['total_confidence'] / stats['count'] if stats['count'] > 0 else 0
                        writer.writerow([f"  {emotion.title()}:", f"{stats['count']} (confianza promedio: {avg_confidence:.3f})"])
            
            logger.info(f"Resumen diario CSV generado: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error al generar resumen diario CSV: {e}")
            return False
