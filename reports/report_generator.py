"""
Generador principal de reportes para el sistema de asistencia y emociones.
"""

import logging
import os
from datetime import datetime
from typing import Dict, List, Optional

from config import Config
from database.database_manager import DatabaseManager

logger = logging.getLogger(__name__)

class ReportGenerator:
    """
    Generador principal de reportes del sistema.
    """
    
    def __init__(self, db_manager: DatabaseManager = None):
        """
        Inicializa el generador de reportes.
        
        Args:
            db_manager (DatabaseManager): Gestor de base de datos
        """
        self.db_manager = db_manager or DatabaseManager()
        self.reports_path = Config.REPORTS_PATH
        
        # Crear directorio de reportes si no existe
        os.makedirs(self.reports_path, exist_ok=True)
        
        logger.info("Generador de reportes inicializado")
    
    def generate_attendance_report(self, session_id: str, format_type: str = None) -> Optional[str]:
        """
        Genera un reporte de asistencia.
        
        Args:
            session_id (str): ID de la sesión
            format_type (str): Formato del reporte (pdf, csv)
            
        Returns:
            Optional[str]: Ruta del archivo generado o None si hay error
        """
        try:
            format_type = format_type or Config.REPORT_FORMAT
            
            # Obtener datos del reporte
            report_data = self.db_manager.get_attendance_report(session_id)
            
            if not report_data:
                logger.error(f"No se encontraron datos para la sesión {session_id}")
                return None
            
            # Generar archivo según el formato
            if format_type.lower() == 'pdf':
                from .pdf_reporter import PDFReporter
                reporter = PDFReporter()
                filename = f"attendance_report_{session_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            elif format_type.lower() == 'csv':
                from .csv_reporter import CSVReporter
                reporter = CSVReporter()
                filename = f"attendance_report_{session_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            else:
                logger.error(f"Formato de reporte no soportado: {format_type}")
                return None
            
            filepath = os.path.join(self.reports_path, filename)
            success = reporter.generate_attendance_report(report_data, filepath)
            
            if success:
                logger.info(f"Reporte de asistencia generado: {filepath}")
                return filepath
            else:
                logger.error("Error al generar reporte de asistencia")
                return None
                
        except Exception as e:
            logger.error(f"Error al generar reporte de asistencia: {e}")
            return None
    
    def generate_emotion_report(self, session_id: str, format_type: str = None) -> Optional[str]:
        """
        Genera un reporte de emociones.
        
        Args:
            session_id (str): ID de la sesión
            format_type (str): Formato del reporte (pdf, csv)
            
        Returns:
            Optional[str]: Ruta del archivo generado o None si hay error
        """
        try:
            format_type = format_type or Config.REPORT_FORMAT
            
            # Obtener datos del reporte
            report_data = self.db_manager.get_emotion_report(session_id)
            
            if not report_data:
                logger.error(f"No se encontraron datos de emociones para la sesión {session_id}")
                return None
            
            # Generar archivo según el formato
            if format_type.lower() == 'pdf':
                from .pdf_reporter import PDFReporter
                reporter = PDFReporter()
                filename = f"emotion_report_{session_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            elif format_type.lower() == 'csv':
                from .csv_reporter import CSVReporter
                reporter = CSVReporter()
                filename = f"emotion_report_{session_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            else:
                logger.error(f"Formato de reporte no soportado: {format_type}")
                return None
            
            filepath = os.path.join(self.reports_path, filename)
            success = reporter.generate_emotion_report(report_data, filepath)
            
            if success:
                logger.info(f"Reporte de emociones generado: {filepath}")
                return filepath
            else:
                logger.error("Error al generar reporte de emociones")
                return None
                
        except Exception as e:
            logger.error(f"Error al generar reporte de emociones: {e}")
            return None
    
    def generate_comprehensive_report(self, session_id: str, format_type: str = None) -> Optional[str]:
        """
        Genera un reporte completo con asistencia y emociones.
        
        Args:
            session_id (str): ID de la sesión
            format_type (str): Formato del reporte (pdf, csv)
            
        Returns:
            Optional[str]: Ruta del archivo generado o None si hay error
        """
        try:
            format_type = format_type or Config.REPORT_FORMAT
            
            # Obtener datos de ambos reportes
            attendance_data = self.db_manager.get_attendance_report(session_id)
            emotion_data = self.db_manager.get_emotion_report(session_id)
            
            if not attendance_data and not emotion_data:
                logger.error(f"No se encontraron datos para la sesión {session_id}")
                return None
            
            # Combinar datos
            comprehensive_data = {
                'attendance': attendance_data,
                'emotions': emotion_data,
                'generated_at': datetime.now().isoformat()
            }
            
            # Generar archivo según el formato
            if format_type.lower() == 'pdf':
                from .pdf_reporter import PDFReporter
                reporter = PDFReporter()
                filename = f"comprehensive_report_{session_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            elif format_type.lower() == 'csv':
                from .csv_reporter import CSVReporter
                reporter = CSVReporter()
                filename = f"comprehensive_report_{session_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            else:
                logger.error(f"Formato de reporte no soportado: {format_type}")
                return None
            
            filepath = os.path.join(self.reports_path, filename)
            success = reporter.generate_comprehensive_report(comprehensive_data, filepath)
            
            if success:
                logger.info(f"Reporte completo generado: {filepath}")
                return filepath
            else:
                logger.error("Error al generar reporte completo")
                return None
                
        except Exception as e:
            logger.error(f"Error al generar reporte completo: {e}")
            return None
    
    def generate_daily_summary(self, date: datetime = None, format_type: str = None) -> Optional[str]:
        """
        Genera un resumen diario de todas las sesiones.
        
        Args:
            date (datetime): Fecha del resumen (por defecto hoy)
            format_type (str): Formato del reporte
            
        Returns:
            Optional[str]: Ruta del archivo generado o None si hay error
        """
        try:
            date = date or datetime.now().date()
            format_type = format_type or Config.REPORT_FORMAT
            
            # Obtener todas las sesiones del día
            session = self.db_manager.get_session()
            try:
                from database.models import ClassSession
                sessions = session.query(ClassSession).filter(
                    func.date(ClassSession.start_time) == date
                ).all()
            finally:
                self.db_manager.close_session(session)
            
            if not sessions:
                logger.warning(f"No se encontraron sesiones para la fecha {date}")
                return None
            
            # Generar datos del resumen
            summary_data = {
                'date': date.isoformat(),
                'total_sessions': len(sessions),
                'sessions': []
            }
            
            for session_obj in sessions:
                attendance_data = self.db_manager.get_attendance_report(session_obj.id)
                emotion_data = self.db_manager.get_emotion_report(session_obj.id)
                
                summary_data['sessions'].append({
                    'session_info': attendance_data.get('session_info', {}),
                    'attendance_stats': attendance_data.get('attendance_stats', {}),
                    'emotion_stats': emotion_data.get('emotion_distribution', {})
                })
            
            # Generar archivo
            if format_type.lower() == 'pdf':
                from .pdf_reporter import PDFReporter
                reporter = PDFReporter()
                filename = f"daily_summary_{date.strftime('%Y%m%d')}.pdf"
            elif format_type.lower() == 'csv':
                from .csv_reporter import CSVReporter
                reporter = CSVReporter()
                filename = f"daily_summary_{date.strftime('%Y%m%d')}.csv"
            else:
                logger.error(f"Formato de reporte no soportado: {format_type}")
                return None
            
            filepath = os.path.join(self.reports_path, filename)
            success = reporter.generate_daily_summary(summary_data, filepath)
            
            if success:
                logger.info(f"Resumen diario generado: {filepath}")
                return filepath
            else:
                logger.error("Error al generar resumen diario")
                return None
                
        except Exception as e:
            logger.error(f"Error al generar resumen diario: {e}")
            return None
    
    def list_available_reports(self) -> List[Dict]:
        """
        Lista todos los reportes disponibles.
        
        Returns:
            List[Dict]: Lista de reportes con información
        """
        try:
            reports = []
            
            if not os.path.exists(self.reports_path):
                return reports
            
            for filename in os.listdir(self.reports_path):
                if filename.endswith(('.pdf', '.csv')):
                    filepath = os.path.join(self.reports_path, filename)
                    file_stats = os.stat(filepath)
                    
                    reports.append({
                        'filename': filename,
                        'filepath': filepath,
                        'size': file_stats.st_size,
                        'created_at': datetime.fromtimestamp(file_stats.st_ctime),
                        'modified_at': datetime.fromtimestamp(file_stats.st_mtime),
                        'type': 'pdf' if filename.endswith('.pdf') else 'csv'
                    })
            
            # Ordenar por fecha de modificación (más recientes primero)
            reports.sort(key=lambda x: x['modified_at'], reverse=True)
            
            return reports
            
        except Exception as e:
            logger.error(f"Error al listar reportes: {e}")
            return []
