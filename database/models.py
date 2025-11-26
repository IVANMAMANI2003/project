"""
Modelos de base de datos para el sistema de asistencia y emociones.
"""

import uuid
from datetime import datetime

from sqlalchemy import (Boolean, Column, DateTime, Float, ForeignKey, Integer,
                        String, Text)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()

class Student(Base):
    """
    Modelo para estudiantes registrados en el sistema.
    """
    __tablename__ = 'students'
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    student_code = Column(String(255), unique=True, nullable=False, index=True)  # Actualizado de String(20) a String(255)
    first_name = Column(String(255), nullable=False)  # Actualizado de String(100) a String(255)
    last_name = Column(String(255), nullable=False)  # Actualizado de String(100) a String(255)
    email = Column(String(255), unique=True, nullable=True)
    phone = Column(String(255), nullable=True)  # Actualizado de String(20) a String(255)
    career = Column(String(255), nullable=True)  # Actualizado de String(100) a String(255)
    semester = Column(Integer, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    face_encoding = Column(Text, nullable=True)  # Agregado según backup
    profile_image_path = Column(String(255), nullable=True)  # Agregado según backup
    
    # Relaciones
    attendances = relationship("Attendance", back_populates="student")
    emotion_records = relationship("EmotionRecord", back_populates="student")
    conversations = relationship("Conversation", foreign_keys="Conversation.student_id", back_populates="student")
    cnn_emotion_predictions = relationship("CNNEmotionPrediction", back_populates="student")
    
    def __repr__(self):
        return f"<Student(id='{self.id}', name='{self.first_name} {self.last_name}', code='{self.student_code}')>"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

class ClassSession(Base):
    """
    Modelo para sesiones de clase.
    """
    __tablename__ = 'class_sessions'
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    session_name = Column(String(200), nullable=False)
    course_code = Column(String(20), nullable=False)
    instructor_name = Column(String(200), nullable=False)
    classroom = Column(String(50), nullable=True)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relaciones
    attendances = relationship("Attendance", back_populates="class_session")
    emotion_records = relationship("EmotionRecord", back_populates="class_session")
    cnn_emotion_predictions = relationship("CNNEmotionPrediction", back_populates="class_session")
    
    def __repr__(self):
        return f"<ClassSession(id='{self.id}', name='{self.session_name}', course='{self.course_code}')>"

class Attendance(Base):
    """
    Modelo para registros de asistencia.
    """
    __tablename__ = 'attendances'
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    student_id = Column(String(36), ForeignKey('students.id'), nullable=False)
    class_session_id = Column(String(36), ForeignKey('class_sessions.id'), nullable=False)
    attendance_time = Column(DateTime, default=datetime.utcnow, nullable=True)
    confidence_score = Column(Float, nullable=True)
    face_encoding_data = Column(Text, nullable=True)  # JSON serializado
    is_verified = Column(Boolean, default=False)
    verification_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=True)
    # Campos adicionales según backup SQL
    attendance_date_time = Column(DateTime, default=datetime.utcnow, nullable=False)  # NOT NULL según backup
    emotion_confidence = Column(Float, nullable=True)
    emotion_detected = Column(String(255), nullable=True)
    image_path = Column(String(255), nullable=True)
    notes = Column(String(255), nullable=True)
    status = Column(String(255), default='present', nullable=False)  # NOT NULL según backup, default='present'
    type = Column(String(255), default='face_recognition', nullable=False)  # NOT NULL según backup, default='face_recognition'
    
    # Relaciones
    student = relationship("Student", back_populates="attendances")
    class_session = relationship("ClassSession", back_populates="attendances")
    
    def __repr__(self):
        return f"<Attendance(id='{self.id}', student='{self.student_id}', session='{self.class_session_id}')>"

class EmotionRecord(Base):
    """
    Modelo para registros de emociones detectadas.
    """
    __tablename__ = 'emotion_records'
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    student_id = Column(String(36), ForeignKey('students.id'), nullable=True)  # Puede ser null si no se reconoce la cara
    class_session_id = Column(String(36), ForeignKey('class_sessions.id'), nullable=False)
    emotion_detected = Column(String(50), nullable=False)
    confidence_score = Column(Float, nullable=False)
    emotion_data = Column(Text, nullable=True)  # JSON con todas las emociones detectadas
    face_location_data = Column(Text, nullable=True)  # JSON con ubicación de la cara
    detection_time = Column(DateTime, default=datetime.utcnow)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relaciones
    student = relationship("Student", back_populates="emotion_records")
    class_session = relationship("ClassSession", back_populates="emotion_records")
    
    def __repr__(self):
        return f"<EmotionRecord(id='{self.id}', emotion='{self.emotion_detected}', confidence='{self.confidence_score}')>"

class FacialEmotionRecord(Base):
    """
    Modelo para registros de emociones faciales detectadas (solo reconocimiento facial, sin voz).
    """
    __tablename__ = 'facial_emotion_records'
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    student_id = Column(String(36), ForeignKey('students.id'), nullable=True)  # Puede ser null si no se reconoce la cara
    emotion_detected = Column(String(50), nullable=False)  # Emoción dominante detectada
    confidence_score = Column(Float, nullable=False)  # Confianza de la emoción dominante
    all_emotions = Column(Text, nullable=True)  # JSON con todas las emociones y sus probabilidades
    face_location = Column(Text, nullable=True)  # JSON con ubicación de la cara (top, right, bottom, left)
    image_path = Column(String(500), nullable=True)  # Ruta de la imagen guardada
    image_base64 = Column(Text, nullable=True)  # Imagen en base64 (opcional, para preview)
    detection_time = Column(DateTime, default=datetime.utcnow, nullable=False)
    notes = Column(Text, nullable=True)  # Notas adicionales
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relaciones
    student = relationship("Student", foreign_keys=[student_id])
    
    def __repr__(self):
        return f"<FacialEmotionRecord(id='{self.id}', emotion='{self.emotion_detected}', confidence='{self.confidence_score}')>"

class SystemLog(Base):
    """
    Modelo para logs del sistema.
    """
    __tablename__ = 'system_logs'
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    log_level = Column(String(20), nullable=False)  # INFO, WARNING, ERROR, DEBUG
    module = Column(String(100), nullable=False)
    message = Column(Text, nullable=False)
    additional_data = Column(Text, nullable=True)  # JSON con datos adicionales
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<SystemLog(id='{self.id}', level='{self.log_level}', module='{self.module}')>"

class SystemConfiguration(Base):
    """
    Modelo para configuraciones del sistema.
    """
    __tablename__ = 'system_configurations'
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    config_key = Column(String(100), unique=True, nullable=False)
    config_value = Column(Text, nullable=False)
    config_type = Column(String(50), nullable=False)  # string, int, float, bool, json
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<SystemConfiguration(id='{self.id}', key='{self.config_key}', value='{self.config_value}')>"

class Conversation(Base):
    """
    Modelo para conversaciones con el bot dinámico.
    """
    __tablename__ = 'conversations'
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    student_id = Column(String(36), ForeignKey('students.id'), nullable=True, index=True)  # Opcional: puede ser conversación anónima
    total_turns = Column(Integer, nullable=False)
    summary = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relaciones
    student = relationship("Student", foreign_keys=[student_id], back_populates="conversations")
    turns = relationship("ConversationTurn", back_populates="conversation", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Conversation(id='{self.id}', total_turns={self.total_turns}, is_active={self.is_active})>"

class ConversationTurn(Base):
    """
    Modelo para turnos individuales de una conversación (usuario + bot).
    """
    __tablename__ = 'conversation_turns'
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    conversation_id = Column(String(36), ForeignKey('conversations.id', ondelete='CASCADE'), nullable=False, index=True)
    turn_number = Column(Integer, nullable=False, index=True)
    
    # Datos del usuario
    user_text = Column(Text, nullable=False)
    user_emotion = Column(String(50), nullable=False, index=True)
    emotion_confidence = Column(Float, nullable=False)
    all_emotion_scores = Column(Text, nullable=True)  # JSON con todas las emociones y scores
    combined_emotion = Column(Text, nullable=True)  # Análisis combinado de texto y tono
    
    # Análisis de texto (sentimiento y emoción del contenido)
    text_sentiment = Column(String(20), nullable=True, index=True)  # positive, negative, neutral
    text_sentiment_score = Column(Float, nullable=True)  # Score de confianza del sentimiento (0.0 - 1.0)
    text_emotion = Column(String(50), nullable=True, index=True)  # Emoción detectada en el texto
    text_emotion_score = Column(Float, nullable=True)  # Score de confianza de la emoción del texto (0.0 - 1.0)
    text_polarity = Column(Float, nullable=True)  # Polaridad del texto (-1.0 a 1.0)
    all_text_sentiment_scores = Column(Text, nullable=True)  # JSON con todos los sentimientos y scores
    
    # Nota: Las columnas valence, arousal, dominance no están en la base de datos actual según el backup
    # Si se necesitan en el futuro, se deben agregar mediante una migración
    
    # Datos del bot
    bot_question = Column(Text, nullable=False)
    ollama_model = Column(String(50), nullable=True)  # Modelo usado (ej: deepseek-r1:8b)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Relaciones
    conversation = relationship("Conversation", back_populates="turns")
    
    def __repr__(self):
        return f"<ConversationTurn(id='{self.id}', turn_number={self.turn_number}, emotion='{self.user_emotion}')>"

class CnnEmotionRecord(Base):
    """
    Modelo para registros de emociones detectadas usando el modelo CNN ResNet50.
    """
    __tablename__ = 'cnn_emotion_records'
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    student_id = Column(String(36), ForeignKey('students.id'), nullable=True)  # Puede ser null si no se reconoce la cara
    emotion_detected = Column(String(50), nullable=False)  # Emoción dominante detectada (Angry, Happy, Neutral, Sad, Surprise, etc.)
    confidence_score = Column(Float, nullable=False)  # Confianza de la emoción dominante (0.0 - 1.0)
    all_emotions = Column(Text, nullable=True)  # JSON con todas las emociones y sus probabilidades
    face_box = Column(Text, nullable=True)  # JSON con ubicación de la cara (x, y, w, h)
    image_path = Column(String(500), nullable=True)  # Ruta de la imagen guardada
    image_base64 = Column(Text, nullable=True)  # Imagen en base64 (opcional, para preview)
    model_version = Column(String(50), nullable=True, default='resnet50')  # Versión del modelo usado
    detection_time = Column(DateTime, default=datetime.utcnow, nullable=False)
    notes = Column(Text, nullable=True)  # Notas adicionales
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relaciones
    student = relationship("Student", foreign_keys=[student_id])
    
    def __repr__(self):
        return f"<CnnEmotionRecord(id='{self.id}', emotion='{self.emotion_detected}', confidence='{self.confidence_score}')>"

class CNNEmotionPrediction(Base):
    """
    Modelo para predicciones de emociones usando CNN-VGG16.
    Registra análisis de imágenes faciales con el modelo de deep learning.
    """
    __tablename__ = 'cnn_emotion_predictions'
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    student_id = Column(String(36), ForeignKey('students.id'), nullable=True, index=True)  # Opcional si no se reconoce
    class_session_id = Column(String(36), ForeignKey('class_sessions.id'), nullable=True, index=True)  # Opcional
    
    # Información de la imagen
    image_path = Column(String(500), nullable=True)  # Ruta de la imagen original
    image_base64 = Column(Text, nullable=True)  # Imagen en base64 si se almacena
    image_width = Column(Integer, nullable=True)
    image_height = Column(Integer, nullable=True)
    
    # Información del modelo
    model_type = Column(String(50), nullable=False, default='custom')  # 'custom' o 'vgg16'
    model_version = Column(String(50), nullable=True)  # Versión del modelo usado
    device_used = Column(String(20), nullable=False, default='cpu')  # 'cpu' o 'cuda'
    
    # Detección de rostros
    faces_detected = Column(Integer, nullable=False, default=1)
    face_bbox_x = Column(Integer, nullable=True)  # Coordenadas del rostro principal
    face_bbox_y = Column(Integer, nullable=True)
    face_bbox_width = Column(Integer, nullable=True)
    face_bbox_height = Column(Integer, nullable=True)
    
    # Predicción principal
    predicted_emotion = Column(String(50), nullable=False, index=True)  # Emoción predicha
    confidence_score = Column(Float, nullable=False, index=True)  # Confianza de la predicción
    emotion_emoji = Column(String(10), nullable=True)  # Emoji asociado
    
    # Probabilidades de todas las emociones (JSON)
    all_probabilities = Column(Text, nullable=True)  # JSON: {"happy": 0.85, "sad": 0.02, ...}
    
    # Probabilidades individuales para consultas rápidas
    prob_angry = Column(Float, nullable=True)
    prob_disgust = Column(Float, nullable=True)
    prob_fear = Column(Float, nullable=True)
    prob_happy = Column(Float, nullable=True)
    prob_neutral = Column(Float, nullable=True)
    prob_sad = Column(Float, nullable=True)
    prob_surprise = Column(Float, nullable=True)
    
    # Metadatos del análisis
    processing_time_ms = Column(Float, nullable=True)  # Tiempo de procesamiento en ms
    analysis_timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    is_verified = Column(Boolean, default=False)  # Si fue verificado manualmente
    verification_notes = Column(Text, nullable=True)
    
    # Contexto adicional
    context_type = Column(String(50), nullable=True)  # 'attendance', 'monitoring', 'analysis'
    session_context = Column(Text, nullable=True)  # JSON con contexto adicional
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relaciones
    student = relationship("Student", back_populates="cnn_emotion_predictions")
    class_session = relationship("ClassSession", back_populates="cnn_emotion_predictions")
    
    def __repr__(self):
        return f"<CNNEmotionPrediction(id='{self.id}', emotion='{self.predicted_emotion}', confidence={self.confidence_score:.3f})>"
    
    @property
    def emotion_summary(self):
        """Resumen de la predicción de emoción"""
        return {
            'emotion': self.predicted_emotion,
            'confidence': self.confidence_score,
            'emoji': self.emotion_emoji,
            'timestamp': self.analysis_timestamp.isoformat() if self.analysis_timestamp else None
        }
    
    @property
    def probabilities_dict(self):
        """Convierte las probabilidades JSON a diccionario"""
        if self.all_probabilities:
            import json
            try:
                return json.loads(self.all_probabilities)
            except:
                pass
        
        # Fallback usando columnas individuales
        return {
            'angry': self.prob_angry or 0.0,
            'disgust': self.prob_disgust or 0.0,
            'fear': self.prob_fear or 0.0,
            'happy': self.prob_happy or 0.0,
            'neutral': self.prob_neutral or 0.0,
            'sad': self.prob_sad or 0.0,
            'surprise': self.prob_surprise or 0.0
        }