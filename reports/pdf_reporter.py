"""
Generador de reportes en formato PDF.
"""

import io
import logging
import os
from datetime import datetime
from typing import Dict, List

import matplotlib.pyplot as plt
import seaborn as sns
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image as RLImage
from reportlab.platypus import (PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

logger = logging.getLogger(__name__)

class PDFReporter:
    """
    Generador de reportes en formato PDF.
    """
    
    def __init__(self):
        """
        Inicializa el generador de reportes PDF.
        """
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
        logger.info("Generador de reportes PDF inicializado")
    
    def _setup_custom_styles(self) -> None:
        """
        Configura estilos personalizados para los reportes.
        """
        # Título principal
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        ))
        
        # Subtítulo
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=20,
            textColor=colors.darkblue
        ))
        
        # Encabezado de sección
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading3'],
            fontSize=14,
            spaceAfter=12,
            textColor=colors.darkgreen
        ))
        
        # Texto normal
        self.styles.add(ParagraphStyle(
            name='CustomNormal',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6
        ))
    
    def generate_attendance_report(self, data: Dict, filepath: str) -> bool:
        """
        Genera un reporte de asistencia en PDF.
        
        Args:
            data (Dict): Datos del reporte de asistencia
            filepath (str): Ruta del archivo a generar
            
        Returns:
            bool: True si se generó exitosamente
        """
        try:
            doc = SimpleDocTemplate(filepath, pagesize=A4)
            story = []
            
            # Título
            story.append(Paragraph("Reporte de Asistencia", self.styles['CustomTitle']))
            story.append(Spacer(1, 20))
            
            # Información de la sesión
            session_info = data.get('session_info', {})
            story.append(Paragraph("Información de la Sesión", self.styles['CustomSubtitle']))
            
            session_data = [
                ['Nombre de la Sesión:', session_info.get('name', 'N/A')],
                ['Código del Curso:', session_info.get('course_code', 'N/A')],
                ['Instructor:', session_info.get('instructor', 'N/A')],
                ['Aula:', session_info.get('classroom', 'N/A')],
                ['Hora de Inicio:', session_info.get('start_time', 'N/A')],
                ['Hora de Fin:', session_info.get('end_time', 'N/A')]
            ]
            
            session_table = Table(session_data, colWidths=[2*inch, 3*inch])
            session_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('BACKGROUND', (1, 0), (1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(session_table)
            story.append(Spacer(1, 20))
            
            # Estadísticas de asistencia
            attendance_stats = data.get('attendance_stats', {})
            story.append(Paragraph("Estadísticas de Asistencia", self.styles['CustomSubtitle']))
            
            stats_data = [
                ['Total de Estudiantes:', str(attendance_stats.get('total_students', 0))],
                ['Estudiantes Presentes:', str(attendance_stats.get('attendance_count', 0))],
                ['Estudiantes Ausentes:', str(attendance_stats.get('absent_count', 0))],
                ['Porcentaje de Asistencia:', f"{attendance_stats.get('attendance_rate', 0)}%"]
            ]
            
            stats_table = Table(stats_data, colWidths=[2*inch, 1*inch])
            stats_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightblue),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('BACKGROUND', (1, 0), (1, -1), colors.lightcyan),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(stats_table)
            story.append(Spacer(1, 20))
            
            # Lista de asistencias
            attendances = data.get('attendances', [])
            if attendances:
                story.append(Paragraph("Lista de Asistencias", self.styles['CustomSubtitle']))
                
                # Encabezados de la tabla
                attendance_headers = ['Estudiante', 'Hora de Asistencia', 'Confianza']
                attendance_data = [attendance_headers]
                
                for att in attendances:
                    attendance_data.append([
                        att.get('student_name', 'N/A'),
                        str(att.get('attendance_time', 'N/A')),
                        f"{att.get('confidence_score', 0):.2f}" if att.get('confidence_score') else 'N/A'
                    ])
                
                attendance_table = Table(attendance_data, colWidths=[2.5*inch, 2*inch, 1*inch])
                attendance_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('FONTSIZE', (0, 1), (-1, -1), 9)
                ]))
                
                story.append(attendance_table)
            
            # Pie de página
            story.append(Spacer(1, 30))
            story.append(Paragraph(f"Reporte generado el: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", 
                                 self.styles['CustomNormal']))
            
            # Generar PDF
            doc.build(story)
            logger.info(f"Reporte de asistencia PDF generado: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error al generar reporte de asistencia PDF: {e}")
            return False
    
    def generate_emotion_report(self, data: Dict, filepath: str) -> bool:
        """
        Genera un reporte de emociones en PDF.
        
        Args:
            data (Dict): Datos del reporte de emociones
            filepath (str): Ruta del archivo a generar
            
        Returns:
            bool: True si se generó exitosamente
        """
        try:
            doc = SimpleDocTemplate(filepath, pagesize=A4)
            story = []
            
            # Título
            story.append(Paragraph("Reporte de Emociones", self.styles['CustomTitle']))
            story.append(Spacer(1, 20))
            
            # Estadísticas generales
            story.append(Paragraph("Estadísticas Generales", self.styles['CustomSubtitle']))
            
            general_stats = [
                ['Total de Detecciones:', str(data.get('total_detections', 0))],
                ['Confianza Promedio:', f"{data.get('average_confidence', 0):.3f}"]
            ]
            
            general_table = Table(general_stats, colWidths=[2*inch, 1*inch])
            general_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightgreen),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('BACKGROUND', (1, 0), (1, -1), colors.lightcyan),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(general_table)
            story.append(Spacer(1, 20))
            
            # Distribución de emociones
            emotion_distribution = data.get('emotion_distribution', {})
            if emotion_distribution:
                story.append(Paragraph("Distribución de Emociones", self.styles['CustomSubtitle']))
                
                # Encabezados
                emotion_headers = ['Emoción', 'Cantidad', 'Porcentaje', 'Confianza Promedio']
                emotion_data = [emotion_headers]
                
                for emotion, stats in emotion_distribution.items():
                    emotion_data.append([
                        emotion.title(),
                        str(stats.get('count', 0)),
                        f"{stats.get('percentage', 0):.1f}%",
                        f"{stats.get('average_confidence', 0):.3f}"
                    ])
                
                emotion_table = Table(emotion_data, colWidths=[1.5*inch, 1*inch, 1*inch, 1.5*inch])
                emotion_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.darkgreen),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('FONTSIZE', (0, 1), (-1, -1), 9)
                ]))
                
                story.append(emotion_table)
                story.append(Spacer(1, 20))
                
                # Generar gráfico de distribución
                try:
                    chart_path = self._create_emotion_chart(emotion_distribution)
                    if chart_path and os.path.exists(chart_path):
                        img = RLImage(chart_path, width=4*inch, height=3*inch)
                        story.append(img)
                        story.append(Spacer(1, 20))
                        # Limpiar archivo temporal
                        os.remove(chart_path)
                except Exception as e:
                    logger.warning(f"No se pudo generar gráfico de emociones: {e}")
            
            # Lista detallada de emociones
            emotions = data.get('emotions', [])
            if emotions:
                story.append(Paragraph("Detalle de Emociones Detectadas", self.styles['CustomSubtitle']))
                
                # Encabezados
                detail_headers = ['Estudiante', 'Emoción', 'Confianza', 'Hora']
                detail_data = [detail_headers]
                
                for emotion in emotions[:20]:  # Limitar a 20 registros para evitar páginas muy largas
                    detail_data.append([
                        emotion.get('student_name', 'Desconocido'),
                        emotion.get('emotion', 'N/A'),
                        f"{emotion.get('confidence', 0):.3f}",
                        str(emotion.get('detection_time', 'N/A'))
                    ])
                
                detail_table = Table(detail_data, colWidths=[2*inch, 1.5*inch, 1*inch, 1.5*inch])
                detail_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.darkred),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('FONTSIZE', (0, 1), (-1, -1), 9)
                ]))
                
                story.append(detail_table)
                
                if len(emotions) > 20:
                    story.append(Spacer(1, 10))
                    story.append(Paragraph(f"... y {len(emotions) - 20} registros más", 
                                         self.styles['CustomNormal']))
            
            # Pie de página
            story.append(Spacer(1, 30))
            story.append(Paragraph(f"Reporte generado el: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", 
                                 self.styles['CustomNormal']))
            
            # Generar PDF
            doc.build(story)
            logger.info(f"Reporte de emociones PDF generado: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error al generar reporte de emociones PDF: {e}")
            return False
    
    def generate_comprehensive_report(self, data: Dict, filepath: str) -> bool:
        """
        Genera un reporte completo en PDF.
        
        Args:
            data (Dict): Datos del reporte completo
            filepath (str): Ruta del archivo a generar
            
        Returns:
            bool: True si se generó exitosamente
        """
        try:
            doc = SimpleDocTemplate(filepath, pagesize=A4)
            story = []
            
            # Título
            story.append(Paragraph("Reporte Completo de Sesión", self.styles['CustomTitle']))
            story.append(Spacer(1, 20))
            
            # Información general
            story.append(Paragraph("Información General", self.styles['CustomSubtitle']))
            story.append(Paragraph(f"Fecha de generación: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", 
                                 self.styles['CustomNormal']))
            story.append(Spacer(1, 20))
            
            # Reporte de asistencia
            attendance_data = data.get('attendance', {})
            if attendance_data:
                story.append(Paragraph("Asistencia", self.styles['SectionHeader']))
                
                session_info = attendance_data.get('session_info', {})
                story.append(Paragraph(f"<b>Sesión:</b> {session_info.get('name', 'N/A')}", 
                                     self.styles['CustomNormal']))
                story.append(Paragraph(f"<b>Curso:</b> {session_info.get('course_code', 'N/A')}", 
                                     self.styles['CustomNormal']))
                story.append(Paragraph(f"<b>Instructor:</b> {session_info.get('instructor', 'N/A')}", 
                                     self.styles['CustomNormal']))
                
                attendance_stats = attendance_data.get('attendance_stats', {})
                story.append(Paragraph(f"<b>Asistencia:</b> {attendance_stats.get('attendance_count', 0)}/{attendance_stats.get('total_students', 0)} ({attendance_stats.get('attendance_rate', 0):.1f}%)", 
                                     self.styles['CustomNormal']))
                
                story.append(Spacer(1, 20))
            
            # Reporte de emociones
            emotion_data = data.get('emotions', {})
            if emotion_data:
                story.append(Paragraph("Emociones", self.styles['SectionHeader']))
                
                story.append(Paragraph(f"<b>Total de detecciones:</b> {emotion_data.get('total_detections', 0)}", 
                                     self.styles['CustomNormal']))
                story.append(Paragraph(f"<b>Confianza promedio:</b> {emotion_data.get('average_confidence', 0):.3f}", 
                                     self.styles['CustomNormal']))
                
                emotion_distribution = emotion_data.get('emotion_distribution', {})
                if emotion_distribution:
                    story.append(Paragraph("<b>Distribución de emociones:</b>", 
                                         self.styles['CustomNormal']))
                    
                    for emotion, stats in emotion_distribution.items():
                        story.append(Paragraph(f"• {emotion.title()}: {stats.get('count', 0)} ({stats.get('percentage', 0):.1f}%)", 
                                             self.styles['CustomNormal']))
            
            # Pie de página
            story.append(Spacer(1, 30))
            story.append(Paragraph("Sistema de Visión Computacional - Universidad", 
                                 self.styles['CustomNormal']))
            
            # Generar PDF
            doc.build(story)
            logger.info(f"Reporte completo PDF generado: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error al generar reporte completo PDF: {e}")
            return False
    
    def generate_daily_summary(self, data: Dict, filepath: str) -> bool:
        """
        Genera un resumen diario en PDF.
        
        Args:
            data (Dict): Datos del resumen diario
            filepath (str): Ruta del archivo a generar
            
        Returns:
            bool: True si se generó exitosamente
        """
        try:
            doc = SimpleDocTemplate(filepath, pagesize=A4)
            story = []
            
            # Título
            story.append(Paragraph("Resumen Diario", self.styles['CustomTitle']))
            story.append(Spacer(1, 20))
            
            # Información del día
            story.append(Paragraph(f"Fecha: {data.get('date', 'N/A')}", 
                                 self.styles['CustomSubtitle']))
            story.append(Paragraph(f"Total de sesiones: {data.get('total_sessions', 0)}", 
                                 self.styles['CustomNormal']))
            story.append(Spacer(1, 20))
            
            # Resumen por sesión
            sessions = data.get('sessions', [])
            for i, session in enumerate(sessions, 1):
                story.append(Paragraph(f"Sesión {i}", self.styles['SectionHeader']))
                
                session_info = session.get('session_info', {})
                story.append(Paragraph(f"<b>Nombre:</b> {session_info.get('name', 'N/A')}", 
                                     self.styles['CustomNormal']))
                story.append(Paragraph(f"<b>Curso:</b> {session_info.get('course_code', 'N/A')}", 
                                     self.styles['CustomNormal']))
                
                attendance_stats = session.get('attendance_stats', {})
                if attendance_stats:
                    story.append(Paragraph(f"<b>Asistencia:</b> {attendance_stats.get('attendance_count', 0)}/{attendance_stats.get('total_students', 0)}", 
                                         self.styles['CustomNormal']))
                
                emotion_stats = session.get('emotion_stats', {})
                if emotion_stats:
                    story.append(Paragraph("<b>Emociones principales:</b>", 
                                         self.styles['CustomNormal']))
                    for emotion, stats in list(emotion_stats.items())[:3]:  # Top 3
                        story.append(Paragraph(f"• {emotion.title()}: {stats.get('count', 0)}", 
                                             self.styles['CustomNormal']))
                
                story.append(Spacer(1, 15))
            
            # Pie de página
            story.append(Spacer(1, 30))
            story.append(Paragraph(f"Resumen generado el: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", 
                                 self.styles['CustomNormal']))
            
            # Generar PDF
            doc.build(story)
            logger.info(f"Resumen diario PDF generado: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error al generar resumen diario PDF: {e}")
            return False
    
    def _create_emotion_chart(self, emotion_distribution: Dict) -> str:
        """
        Crea un gráfico de distribución de emociones.
        
        Args:
            emotion_distribution (Dict): Distribución de emociones
            
        Returns:
            str: Ruta del archivo de imagen generado
        """
        try:
            # Configurar matplotlib
            plt.style.use('seaborn-v0_8')
            fig, ax = plt.subplots(figsize=(8, 6))
            
            # Preparar datos
            emotions = list(emotion_distribution.keys())
            counts = [stats['count'] for stats in emotion_distribution.values()]
            
            # Crear gráfico de barras
            bars = ax.bar(emotions, counts, color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD', '#98D8C8'])
            
            # Personalizar gráfico
            ax.set_title('Distribución de Emociones Detectadas', fontsize=14, fontweight='bold')
            ax.set_xlabel('Emociones', fontsize=12)
            ax.set_ylabel('Cantidad', fontsize=12)
            
            # Rotar etiquetas del eje x
            plt.xticks(rotation=45, ha='right')
            
            # Añadir valores en las barras
            for bar, count in zip(bars, counts):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                       f'{count}', ha='center', va='bottom')
            
            # Ajustar layout
            plt.tight_layout()
            
            # Guardar en archivo temporal
            temp_path = f"temp_emotion_chart_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            plt.savefig(temp_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return temp_path
            
        except Exception as e:
            logger.error(f"Error al crear gráfico de emociones: {e}")
            return None
