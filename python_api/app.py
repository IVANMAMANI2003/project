"""
API Python para integración con Spring Boot
Sistema de Reconocimiento Facial y Detección de Emociones
"""

import base64
import json
import logging
import os
import sys
from datetime import datetime

import cv2
import numpy as np
from flask import Flask, jsonify, request, send_file
from flask_cors import CORS

# Añadir el directorio del proyecto Python al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config_laptop import Config
from database.database_manager import DatabaseManager
from models.emotion_detection import EmotionDetectionModel
from models.emotion_face import \
    EmotionDetectionModel as FacialEmotionDetectionModel
# Importar módulos del sistema existente
from models.face_recognition import FaceRecognitionModel

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configurar CORS para permitir peticiones desde el frontend Angular
CORS(app, resources={
    r"/*": {
        "origins": ["http://localhost:4200", "http://127.0.0.1:4200"],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization", "Access-Control-Allow-Origin"]
    }
})

# Inicializar modelos
face_model = None
emotion_model = None
facial_emotion_model = None  # Modelo específico para reconocimiento facial de emociones
cnn_emotion_model = None  # Modelo CNN ResNet50 para emociones
db_manager = None
voice_fusion = None
ollama_client = None
cnn_emotion_predictor = None

def initialize_models():
    """Inicializa los modelos de reconocimiento facial y detección de emociones"""
    global face_model, emotion_model, facial_emotion_model, cnn_emotion_model, db_manager, voice_fusion, ollama_client, cnn_emotion_predictor
    
    try:
        logger.info("Inicializando modelos...")
        
        # Inicializar modelo de reconocimiento facial
        face_model = FaceRecognitionModel()
        logger.info("✅ Modelo de reconocimiento facial inicializado")
        
        # Inicializar modelo de detección de emociones
        emotion_model = EmotionDetectionModel()
        logger.info("✅ Modelo de detección de emociones inicializado")
        
        # Inicializar modelo de detección de emociones faciales
        facial_emotion_model = FacialEmotionDetectionModel()
        logger.info("✅ Modelo de detección de emociones faciales inicializado")
        
        # Inicializar modelo CNN ResNet50 (opcional, puede fallar si no está entrenado)
        try:
            from models.cnn_emotion_detection import ResNet50EmotionModel
            cnn_emotion_model = ResNet50EmotionModel()
            logger.info("✅ Modelo CNN ResNet50 inicializado")
        except Exception as e:
            logger.warning(f"⚠️  Modelo CNN ResNet50 no disponible: {e}")
            logger.info("   Entrena el modelo ejecutando: python models/cnn_emotion_detection/train_resnet50_emotion.py")
            cnn_emotion_model = None
        
        # Inicializar modelo CNN-VGG16 para emociones
        try:
            from models.model_ccna_vgg16 import EmotionPredictor
            model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                    'models', 'model-ccna-vgg16', 'best_emotion_model.pth')
            
            if os.path.exists(model_path):
                cnn_emotion_predictor = EmotionPredictor(
                    model_path=model_path,
                    model_type='custom',
                    device='auto'
                )
                logger.info("✅ Modelo CNN-VGG16 de emociones inicializado")
            else:
                logger.warning(f"⚠️ Modelo CNN-VGG16 no encontrado en: {model_path}")
                cnn_emotion_predictor = None
        except Exception as e:
            logger.warning(f"⚠️ Error inicializando modelo CNN-VGG16: {e}")
            cnn_emotion_predictor = None
        
        # Inicializar gestor de base de datos
        db_manager = DatabaseManager()
        logger.info("✅ Gestor de base de datos inicializado")
        
        logger.info("🎉 Todos los modelos inicializados correctamente")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error al inicializar modelos: {e}")
        return False

def base64_to_image(base64_string):
    """Convierte string base64 a imagen OpenCV"""
    try:
        # Remover prefijo data:image/...;base64, si existe
        if ',' in base64_string:
            base64_string = base64_string.split(',')[1]
        
        # Decodificar base64
        image_data = base64.b64decode(base64_string)
        
        # Convertir a array numpy
        nparr = np.frombuffer(image_data, np.uint8)
        
        # Decodificar imagen
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        return image
    except Exception as e:
        logger.error(f"Error al decodificar imagen: {e}")
        return None

def image_to_base64(image):
    """Convierte imagen OpenCV a string base64"""
    try:
        # Codificar imagen
        _, buffer = cv2.imencode('.jpg', image)
        
        # Convertir a base64
        image_base64 = base64.b64encode(buffer).decode('utf-8')
        
        return image_base64
    except Exception as e:
        logger.error(f"Error al codificar imagen: {e}")
        return None

@app.route('/health', methods=['GET'])
def health_check():
    """Endpoint de verificación de salud"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'models_loaded': face_model is not None and emotion_model is not None
    })

@app.route('/recognize', methods=['POST'])
@app.route('/recognize_face', methods=['POST'])
def recognize_face():
    """Endpoint para reconocimiento facial"""
    try:
        data = request.get_json()
        
        if not data or 'image_base64' not in data:
            return jsonify({
                'success': False,
                'message': 'Imagen base64 requerida'
            }), 400
        
        # Decodificar imagen
        image = base64_to_image(data['image_base64'])
        if image is None:
            return jsonify({
                'success': False,
                'message': 'Error al decodificar imagen'
            }), 400
        
        # Detectar caras
        face_locations = face_model.detect_faces(image)
        
        if not face_locations:
            return jsonify({
                'success': False,
                'message': 'No se detectaron caras en la imagen'
            }), 400
        
        # Reconocer caras
        recognized_faces = face_model.recognize_faces(image, face_locations)
        
        if not recognized_faces:
            # Guardar imagen incluso si no se reconoce
            image_filename = f"attendance_unknown_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            image_path = os.path.join('uploads', image_filename)
            os.makedirs('uploads', exist_ok=True)
            cv2.imwrite(image_path, image)
            
            # Registrar intento de asistencia sin reconocimiento
            if db_manager:
                try:
                    attendance_data = {
                        'student_id': None,
                        'attendance_date_time': datetime.now(),
                        'type': 'FACIAL_RECOGNITION',
                        'status': 'UNRECOGNIZED',
                        'emotion_detected': 'unknown',
                        'emotion_confidence': 0.0,
                        'image_path': image_path,
                        'notes': "Intento de reconocimiento facial - No se reconoció cara"
                    }
                    attendance = db_manager.record_attendance(attendance_data)
                    logger.info(f"Intento de asistencia registrado: {attendance.id if attendance else 'Error'}")
                except Exception as e:
                    logger.error(f"Error guardando intento en BD: {e}")
            
            return jsonify({
                'success': False,
                'student_found': False,
                'message': 'No se reconoció ninguna cara conocida',
                'image_path': image_path
            }), 200
        
        # Obtener la primera cara reconocida
        face_info = recognized_faces[0]
        student_id = face_info.get('student_id')
        student_name = face_info.get('student_name')
        student_code = face_info.get('student_code')
        confidence = face_info.get('confidence', 0.0)
        
        # Detectar emociones
        emotions = emotion_model.detect_emotions_in_frame(image, face_locations)
        emotion_info = emotions[0] if emotions else {}
        
        # Guardar imagen
        image_filename = f"attendance_{student_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        image_path = os.path.join('uploads', image_filename)
        os.makedirs('uploads', exist_ok=True)
        cv2.imwrite(image_path, image)
        
        # Guardar en la base de datos si está disponible
        if db_manager:
            try:
                # Registrar asistencia
                attendance_data = {
                    'student_id': student_id,
                    'attendance_date_time': datetime.now(),
                    'type': 'FACIAL_RECOGNITION',
                    'status': 'PRESENT',
                    'emotion_detected': emotion_info.get('dominant_emotion', 'unknown'),
                    'emotion_confidence': emotion_info.get('emotion_confidence', 0.0),
                    'image_path': image_path,
                    'notes': f"Reconocimiento facial - Confianza: {confidence:.2f}"
                }
                attendance = db_manager.record_attendance(attendance_data)
                
                # Registrar emoción
                emotion_data = {
                    'student_id': student_id,
                    'emotion_type': emotion_info.get('dominant_emotion', 'unknown'),
                    'confidence_score': emotion_info.get('emotion_confidence', 0.0),
                    'detection_timestamp': datetime.now(),
                    'image_path': image_path
                }
                emotion_record = db_manager.record_emotion(emotion_data)
                
                logger.info(f"Asistencia registrada en BD: {attendance.id if attendance else 'Error'}")
                
            except Exception as e:
                logger.error(f"Error guardando en BD: {e}")
        
        return jsonify({
            'success': True,
            'student_found': True,
            'student_name': student_name,
            'student_code': student_code,
            'student_id': student_id,
            'confidence': confidence,
            'emotion': emotion_info.get('dominant_emotion', 'unknown'),
            'emotion_confidence': emotion_info.get('emotion_confidence', 0.0),
            'image_path': image_path,
            'message': 'Cara reconocida exitosamente'
        })
        
    except Exception as e:
        logger.error(f"Error en reconocimiento facial: {e}")
        return jsonify({
            'success': False,
            'message': f'Error interno: {str(e)}'
        }), 500

@app.route('/emotions', methods=['POST'])
def detect_emotions():
    """Endpoint para detección de emociones"""
    try:
        data = request.get_json()
        
        if not data or 'image_base64' not in data:
            return jsonify({
                'success': False,
                'message': 'Imagen base64 requerida'
            }), 400
        
        # Decodificar imagen
        image = base64_to_image(data['image_base64'])
        if image is None:
            return jsonify({
                'success': False,
                'message': 'Error al decodificar imagen'
            }), 400
        
        # Detectar caras
        face_locations = face_model.detect_faces(image) if face_model else []
        
        # Detectar emociones
        emotions = emotion_model.detect_emotions_in_frame(image, face_locations)
        
        if not emotions:
            return jsonify({
                'success': False,
                'message': 'No se detectaron emociones'
            }), 400
        
        # Obtener la primera emoción detectada
        emotion_info = emotions[0]
        
        return jsonify({
            'success': True,
            'message': 'Emociones detectadas exitosamente',
            'data': {
                'emotion': emotion_info.get('dominant_emotion', 'unknown'),
                'confidence': emotion_info.get('emotion_confidence', 0.0),
                'all_emotions': emotion_info.get('all_emotions', {})
            }
        })
        
    except Exception as e:
        logger.error(f"Error en detección de emociones: {e}")
        return jsonify({
            'success': False,
            'message': f'Error interno: {str(e)}'
        }), 500

@app.route('/students', methods=['GET'])
def get_students():
    """Endpoint para obtener estudiantes (para sincronización con Spring Boot)"""
    try:
        if not db_manager:
            return jsonify({
                'success': False,
                'message': 'Base de datos no disponible'
            }), 500
        
        # Obtener estudiantes de la base de datos
        students = db_manager.get_all_students()
        
        return jsonify({
            'success': True,
            'data': students
        })
        
    except Exception as e:
        logger.error(f"Error al obtener estudiantes: {e}")
        return jsonify({
            'success': False,
            'message': f'Error interno: {str(e)}'
        }), 500

@app.route('/students/<int:student_id>/face', methods=['POST'])
def register_student_face(student_id):
    """Endpoint para registrar la cara de un estudiante"""
    try:
        data = request.get_json()
        
        if not data or 'image_base64' not in data:
            return jsonify({
                'success': False,
                'message': 'Imagen base64 requerida'
            }), 400
        
        # Decodificar imagen
        image = base64_to_image(data['image_base64'])
        if image is None:
            return jsonify({
                'success': False,
                'message': 'Error al decodificar imagen'
            }), 400
        
        # Detectar caras
        face_locations = face_model.detect_faces(image)
        
        if not face_locations:
            return jsonify({
                'success': False,
                'message': 'No se detectaron caras en la imagen'
            }), 400
        
        # Registrar cara del estudiante
        success = face_model.add_student_face(student_id, image, face_locations[0])
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Cara del estudiante registrada exitosamente'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Error al registrar la cara del estudiante'
            }), 500
        
    except Exception as e:
        logger.error(f"Error al registrar cara del estudiante: {e}")
        return jsonify({
            'success': False,
            'message': f'Error interno: {str(e)}'
        }), 500

@app.route('/student_photo/<student_id>', methods=['GET'])
def get_student_photo(student_id):
    """Obtener foto de un estudiante específico"""
    try:
        # Buscar el estudiante en la base de datos
        student = db_manager.get_student_by_id(student_id)
        
        if not student:
            return jsonify({
                'error': 'Estudiante no encontrado'
            }), 404
        
        # Buscar foto en el dataset LFW
        lfw_path = "data-entrenamiento/dataset-asistencia/lfw-classified"
        student_name = f"{student.first_name}_{student.last_name}".replace(' ', '_')
        
        # Buscar la carpeta del estudiante
        if os.path.exists(lfw_path):
            for folder in os.listdir(lfw_path):
                if student_name.lower() in folder.lower() or folder.lower() in student_name.lower():
                    folder_path = os.path.join(lfw_path, folder)
                    if os.path.isdir(folder_path):
                        # Buscar la primera imagen
                        for file in os.listdir(folder_path):
                            if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                                image_path = os.path.join(folder_path, file)
                                return send_file(image_path, mimetype='image/jpeg')
        
        # Si no se encuentra la foto, devolver una imagen por defecto
        default_image = "assets/default-student.jpg"
        if os.path.exists(default_image):
            return send_file(default_image, mimetype='image/jpeg')
        else:
            return jsonify({
                'error': 'Foto no encontrada'
            }), 404
            
    except Exception as e:
        logger.error(f"Error obteniendo foto del estudiante {student_id}: {e}")
        return jsonify({
            'error': 'Error interno del servidor'
        }), 500

@app.route('/register_student', methods=['POST'])
def register_student():
    """Registrar nuevo estudiante con fotos y entrenarlo"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'Datos requeridos'
            }), 400
        
        # Validar datos requeridos
        required_fields = ['studentCode', 'firstName', 'lastName', 'email', 'semester', 'career', 'photos']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Campo requerido: {field}'
                }), 400
        
        # Generar ID único para el estudiante
        import uuid
        student_id = str(uuid.uuid4())
        
        # Crear datos del estudiante
        student_data = {
            'id': student_id,
            'student_code': data['studentCode'],
            'first_name': data['firstName'],
            'last_name': data['lastName'],
            'email': data['email'],
            'phone': data.get('phone', ''),
            'semester': data['semester'],
            'career': data['career']
        }
        
        # Registrar estudiante en la base de datos
        success = db_manager.register_student(student_data)
        
        if not success:
            return jsonify({
                'success': False,
                'message': 'Error al registrar estudiante en la base de datos'
            }), 500
        
        # Procesar fotos y entrenar modelo
        photos_processed = 0
        face_model = FaceRecognitionModel()
        
        # Crear directorio para fotos del estudiante
        import os
        photos_dir = f"../backend/src/main/resources/static/student-photos"
        os.makedirs(photos_dir, exist_ok=True)
        
        # Guardar la primera foto como foto de perfil
        profile_photo_path = None
        
        for i, photo_base64 in enumerate(data['photos']):
            try:
                # Decodificar imagen base64
                import base64
                image_data = base64.b64decode(photo_base64.split(',')[1])
                nparr = np.frombuffer(image_data, np.uint8)
                image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                if image is not None:
                    # Guardar foto en el backend
                    photo_filename = f"{student_id}_{i+1}.jpg"
                    photo_path = os.path.join(photos_dir, photo_filename)
                    cv2.imwrite(photo_path, image)
                    
                    # Guardar la primera foto como foto de perfil
                    if i == 0:
                        profile_photo_path = f"/api/photos/student/{student_id}"
                    
                    # Detectar cara en la imagen
                    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
                    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                    faces = face_cascade.detectMultiScale(gray, 1.1, 4)
                    
                    if len(faces) > 0:
                        # Usar la primera cara detectada
                        (x, y, w, h) = faces[0]
                        face_region = gray[y:y+h, x:x+w]
                        face_region = cv2.resize(face_region, (100, 100))
                        
                        # Crear encoding facial
                        face_encoding = face_region.flatten()
                        
                        # Agregar al modelo
                        face_model.add_student_face_with_encoding(
                            student_id=student_id,
                            student_name=f"{data['firstName']} {data['lastName']}",
                            face_encoding=face_encoding
                        )
                        
                        photos_processed += 1
                        
            except Exception as e:
                logger.error(f"Error procesando foto {i+1}: {e}")
                continue
        
        # Actualizar el estudiante con la ruta de la foto de perfil
        if profile_photo_path:
            db_manager.update_student_photo(student_id, profile_photo_path)
        
        # Guardar modelo actualizado
        face_model.save_face_encodings()
        
        return jsonify({
            'success': True,
            'message': f'Estudiante registrado exitosamente. {photos_processed} fotos procesadas.',
            'student_id': student_id,
            'photos_processed': photos_processed
        }), 200
        
    except Exception as e:
        logger.error(f"Error registrando estudiante: {e}")
        return jsonify({
            'success': False,
            'message': f'Error interno: {str(e)}'
        }), 500

@app.route('/analyze_voice', methods=['POST'])
def analyze_voice():
    """
    Analiza audio de voz usando voice_ai_module (STT + SER)
    """
    try:
        data = request.get_json()
        
        if not data:
            logger.error("Request sin datos JSON")
            return jsonify({
                'success': False,
                'message': 'Request debe contener JSON'
            }), 400
        
        if 'audio_base64' not in data:
            logger.error("Request sin campo audio_base64")
            return jsonify({
                'success': False,
                'message': 'audio_base64 es requerido'
            }), 400
        
        audio_base64 = data['audio_base64']
        if not audio_base64 or len(audio_base64) == 0:
            logger.error("audio_base64 está vacío")
            return jsonify({
                'success': False,
                'message': 'audio_base64 no puede estar vacío'
            }), 400
        
        logger.info(f"Recibido audio base64 de {len(audio_base64)} caracteres")
        
        # Lazy import para evitar errores si no está instalado
        try:
            import io

            import numpy as np
            import soundfile as sf

            from models.voice_ai_module import VoiceAIFusion
        except ImportError as e:
            return jsonify({
                'success': False,
                'message': f'Módulo de voz no disponible: {str(e)}'
            }), 500
        
        # Inicializar voice_fusion si no está inicializado
        global voice_fusion
        if voice_fusion is None:
            logger.info("Inicializando módulo de voz...")
            voice_fusion = VoiceAIFusion()
        
        # Decodificar audio base64
        try:
            audio_bytes = base64.b64decode(audio_base64)
            logger.info(f"Audio decodificado: {len(audio_bytes)} bytes")
        except Exception as e:
            logger.error(f"Error decodificando base64: {e}")
            return jsonify({
                'success': False,
                'message': f'Error decodificando audio base64: {str(e)}'
            }), 400
        
        # Leer audio desde bytes (soporta WebM, WAV, y otros formatos)
        audio_io = io.BytesIO(audio_bytes)
        
        # Intentar leer con librosa primero (soporta más formatos incluyendo WebM)
        audio_data = None
        sample_rate = None
        
        try:
            import librosa
            audio_io.seek(0)
            # librosa puede manejar WebM y otros formatos (requiere ffmpeg)
            try:
                audio_data, sample_rate = librosa.load(audio_io, sr=16000, mono=True, duration=None)
                logger.info(f"✅ Audio cargado con librosa: {len(audio_data)} muestras, {sample_rate} Hz")
            except Exception as librosa_error:
                logger.warning(f"Librosa falló (puede requerir ffmpeg): {librosa_error}")
                # Intentar sin especificar sample rate
                audio_io.seek(0)
                audio_data, sample_rate = librosa.load(audio_io, mono=True, duration=None)
                # Resamplear a 16 kHz
                if sample_rate != 16000:
                    audio_data = librosa.resample(audio_data, orig_sr=sample_rate, target_sr=16000)
                    sample_rate = 16000
                logger.info(f"✅ Audio cargado con librosa (sin sr): {len(audio_data)} muestras, {sample_rate} Hz")
        except Exception as e:
            logger.warning(f"Error con librosa: {e}")
            # Si librosa falla, intentar con soundfile
            try:
                audio_io.seek(0)
                audio_data, sample_rate = sf.read(audio_io)
                logger.info(f"✅ Audio cargado con soundfile: {len(audio_data)} muestras, {sample_rate} Hz")
                
                # Convertir a mono si es estéreo
                if audio_data.ndim > 1:
                    audio_data = np.mean(audio_data, axis=1)
                
                # Resamplear a 16 kHz si es necesario
                if sample_rate != 16000:
                    try:
                        import librosa
                        audio_data = librosa.resample(audio_data, orig_sr=sample_rate, target_sr=16000)
                        sample_rate = 16000
                    except:
                        logger.warning(f"No se pudo resamplear de {sample_rate} a 16000 Hz")
            except Exception as e2:
                logger.error(f"❌ Error leyendo audio con ambos métodos: {e}, {e2}")
                return jsonify({
                    'success': False,
                    'message': f'Error al leer audio. Formatos soportados: WAV, WebM (requiere ffmpeg para WebM). Error librosa: {str(e)}, Error soundfile: {str(e2)}'
                }), 400
        
        if audio_data is None or len(audio_data) == 0:
            logger.error("No se pudo cargar el audio")
            return jsonify({
                'success': False,
                'message': 'No se pudo procesar el audio. Verifica que el formato sea válido.'
            }), 400
        
        # Asegurar que el audio esté en formato float32 y rango [-1, 1]
        if audio_data.dtype != np.float32:
            audio_data = audio_data.astype(np.float32)
        
        # Normalizar si es necesario
        max_val = np.abs(audio_data).max()
        if max_val > 1.0:
            audio_data = audio_data / max_val
        
        # Validar que el audio tenga datos
        if len(audio_data) == 0:
            logger.error("Audio vacío después de procesar")
            return jsonify({
                'success': False,
                'message': 'El audio está vacío o no se pudo procesar'
            }), 400
        
        logger.info(f"Procesando audio: {len(audio_data)} muestras, {sample_rate} Hz")
        
        # Procesar audio (STT + SER)
        result = voice_fusion.process(audio_data, sample_rate=sample_rate, language='es')
        
        transcription = result.get('transcription', '')
        emotion = result.get('voice_emotion_tone', 'neutral')
        tone_score = result.get('tone_score', 0.0)
        all_scores = result.get('all_tone_scores', {})
        combined_emotion = result.get('combined_emotion', '')
        
        # Análisis de texto (nuevo)
        text_sentiment = result.get('text_sentiment', 'neutral')
        text_sentiment_score = result.get('text_sentiment_score', 0.0)
        text_emotion = result.get('text_emotion', 'neutral')
        text_emotion_score = result.get('text_emotion_score', 0.0)
        text_polarity = result.get('text_polarity', 0.0)
        all_text_sentiment_scores = result.get('text_sentiment_result', {}).get('all_sentiment_scores', {})
        
        # Dimensiones del modelo avanzado
        valence = result.get('valence', 0.0)
        arousal = result.get('arousal', 0.0)
        dominance = result.get('dominance', 0.0)
        
        # Log detallado para debugging
        logger.info(f"📊 Análisis completado:")
        logger.info(f"   Texto: '{transcription[:50]}{'...' if len(transcription) > 50 else ''}'")
        logger.info(f"   Emoción por voz: {emotion} (confianza: {tone_score:.2%})")
        logger.info(f"   Dimensiones - Valence: {valence:.3f}, Arousal: {arousal:.3f}, Dominance: {dominance:.3f}")
        logger.info(f"   Sentimiento del texto: {text_sentiment} (confianza: {text_sentiment_score:.2%})")
        logger.info(f"   Emoción del texto: {text_emotion} (confianza: {text_emotion_score:.2%})")
        logger.info(f"   Polaridad del texto: {text_polarity:.2f}")
        logger.info(f"   Todas las emociones de voz: {all_scores}")
        logger.info(f"   Tipo de all_scores: {type(all_scores)}, Longitud: {len(all_scores) if isinstance(all_scores, dict) else 'N/A'}")
        if isinstance(all_scores, dict) and len(all_scores) > 0:
            logger.info(f"   Ejemplo de scores: {dict(list(all_scores.items())[:3])}")
        logger.info(f"   Análisis combinado: {combined_emotion[:100]}...")
        
        return jsonify({
            'success': True,
            'transcription': transcription,
            'voice_emotion_tone': emotion,
            'tone_score': tone_score,
            'all_tone_scores': all_scores,
            'combined_emotion': combined_emotion,
            # Dimensiones del modelo avanzado
            'valence': valence,
            'arousal': arousal,
            'dominance': dominance,
            # Análisis de texto
            'text_sentiment': text_sentiment,
            'text_sentiment_score': text_sentiment_score,
            'text_emotion': text_emotion,
            'text_emotion_score': text_emotion_score,
            'text_polarity': text_polarity,
            'all_text_sentiment_scores': all_text_sentiment_scores
        }), 200
        
    except Exception as e:
        logger.error(f"Error analizando voz: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({
            'success': False,
            'message': f'Error interno: {str(e)}',
            'error_type': type(e).__name__
        }), 500

@app.route('/generate_question', methods=['POST'])
def generate_question():
    """
    Genera una pregunta adaptativa usando Ollama
    """
    try:
        data = request.get_json()
        
        if not data or 'user_text' not in data or 'user_emotion' not in data:
            return jsonify({
                'success': False,
                'message': 'user_text y user_emotion son requeridos'
            }), 400
        
        # Lazy import
        try:
            from models.bot_dynamic import OllamaClient
        except ImportError as e:
            return jsonify({
                'success': False,
                'message': f'Módulo de bot no disponible: {str(e)}'
            }), 500
        
        # Inicializar ollama_client si no está inicializado
        global ollama_client
        if ollama_client is None:
            logger.info("Inicializando cliente de Ollama...")
            ollama_client = OllamaClient(
                base_url="http://localhost:11434",
                model="deepseek-r1:8b"
            )
        
        # Generar pregunta con análisis de texto
        question = ollama_client.generate_adaptive_question(
            user_text=data['user_text'],
            user_emotion=data['user_emotion'],
            valence=data.get('valence'),
            arousal=data.get('arousal'),
            dominance=data.get('dominance'),
            context=data.get('context'),
            text_sentiment=data.get('text_sentiment'),
            text_emotion=data.get('text_emotion'),
            text_polarity=data.get('text_polarity')
        )
        
        return jsonify({
            'success': True,
            'question': question
        }), 200
        
    except Exception as e:
        logger.error(f"Error generando pregunta: {e}")
        return jsonify({
            'success': False,
            'message': f'Error interno: {str(e)}'
        }), 500

@app.route('/facial-emotions/detect', methods=['POST'])
def detect_facial_emotions():
    """Endpoint para detección de emociones faciales (solo reconocimiento facial)"""
    try:
        data = request.get_json()
        
        if not data or 'image_base64' not in data:
            return jsonify({
                'success': False,
                'message': 'Imagen base64 requerida'
            }), 400
        
        if not facial_emotion_model:
            return jsonify({
                'success': False,
                'message': 'Modelo de emociones faciales no disponible'
            }), 500
        
        # Decodificar imagen
        image = base64_to_image(data['image_base64'])
        if image is None:
            return jsonify({
                'success': False,
                'message': 'Error al decodificar imagen'
            }), 400
        
        # Detectar emociones faciales
        emotions = facial_emotion_model.detect_emotions_in_frame(image)
        
        if not emotions:
            return jsonify({
                'success': False,
                'message': 'No se detectaron caras o emociones en la imagen'
            }), 400
        
        # Obtener la primera emoción detectada
        emotion_info = emotions[0]
        
        # Guardar imagen
        image_filename = f"facial_emotion_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        image_path = os.path.join('uploads', image_filename)
        os.makedirs('uploads', exist_ok=True)
        cv2.imwrite(image_path, image)
        
        # Convertir tipos numpy a tipos nativos de Python para JSON serialization
        face_location = emotion_info.get('face_location')
        if face_location is not None:
            # Convertir tuple/array de numpy a lista de ints
            try:
                import numpy as np
                if isinstance(face_location, (tuple, list, np.ndarray)):
                    face_location = [int(x) for x in face_location]
            except Exception as e:
                logger.warning(f"Error convirtiendo face_location: {e}")
                face_location = None
        
        # Convertir all_emotions a tipos nativos
        all_emotions = emotion_info.get('all_emotions', {})
        if all_emotions:
            try:
                import numpy as np
                all_emotions_clean = {}
                for key, value in all_emotions.items():
                    if isinstance(value, (np.integer, np.floating)):
                        all_emotions_clean[key] = float(value)
                    elif isinstance(value, (int, float)):
                        all_emotions_clean[key] = float(value)
                    else:
                        all_emotions_clean[key] = value
                all_emotions = all_emotions_clean
            except Exception as e:
                logger.warning(f"Error convirtiendo all_emotions: {e}")
        
        # Preparar datos para guardar en BD
        student_id = data.get('student_id')  # Opcional: si se reconoce al estudiante
        
        emotion_record_data = {
            'student_id': student_id,
            'emotion_detected': emotion_info.get('dominant_emotion', 'unknown'),
            'confidence_score': float(emotion_info.get('emotion_confidence', 0.0)),
            'all_emotions': all_emotions,
            'face_location': face_location,
            'image_path': image_path,
            'image_base64': data.get('image_base64'),  # Guardar para preview
            'notes': data.get('notes')
        }
        
        # Guardar en la base de datos
        emotion_record = None
        if db_manager:
            try:
                emotion_record = db_manager.record_facial_emotion(emotion_record_data)
                logger.info(f"Emoción facial registrada en BD: {emotion_record.id if emotion_record else 'Error'}")
            except Exception as e:
                logger.error(f"Error guardando emoción facial en BD: {e}")
        
        return jsonify({
            'success': True,
            'message': 'Emoción facial detectada exitosamente',
            'data': {
                'id': emotion_record.id if emotion_record else None,
                'emotion': emotion_info.get('dominant_emotion', 'unknown'),
                'confidence': float(emotion_info.get('emotion_confidence', 0.0)),
                'all_emotions': all_emotions,
                'face_location': face_location,
                'image_path': image_path,
                'detection_time': datetime.now().isoformat()
            }
        })
        
    except Exception as e:
        logger.error(f"Error en detección de emociones faciales: {e}")
        return jsonify({
            'success': False,
            'message': f'Error interno: {str(e)}'
        }), 500

@app.route('/facial-emotions', methods=['GET'])
def get_facial_emotions():
    """Endpoint para obtener historial de emociones faciales"""
    try:
        if not db_manager:
            return jsonify({
                'success': False,
                'message': 'Base de datos no disponible'
            }), 500
        
        # Parámetros de consulta
        student_id = request.args.get('student_id')
        limit = int(request.args.get('limit', 100))
        offset = int(request.args.get('offset', 0))
        
        # Obtener emociones faciales
        emotions = db_manager.get_facial_emotions(
            student_id=student_id,
            limit=limit,
            offset=offset
        )
        
        # Convertir a formato JSON
        emotions_data = []
        for emotion in emotions:
            emotions_data.append({
                'id': emotion.id,
                'student_id': emotion.student_id,
                'student_name': emotion.student.full_name if emotion.student else None,
                'emotion_detected': emotion.emotion_detected,
                'confidence_score': emotion.confidence_score,
                'all_emotions': json.loads(emotion.all_emotions) if emotion.all_emotions else {},
                'face_location': json.loads(emotion.face_location) if emotion.face_location else None,
                'image_path': emotion.image_path,
                'image_base64': emotion.image_base64,
                'detection_time': emotion.detection_time.isoformat() if emotion.detection_time else None,
                'notes': emotion.notes,
                'created_at': emotion.created_at.isoformat() if emotion.created_at else None
            })
        
        return jsonify({
            'success': True,
            'data': emotions_data,
            'count': len(emotions_data)
        })
        
    except Exception as e:
        logger.error(f"Error al obtener emociones faciales: {e}")
        return jsonify({
            'success': False,
            'message': f'Error interno: {str(e)}'
        }), 500

@app.route('/facial-emotions/<emotion_id>', methods=['GET'])
def get_facial_emotion_by_id(emotion_id):
    """Endpoint para obtener una emoción facial por ID"""
    try:
        if not db_manager:
            return jsonify({
                'success': False,
                'message': 'Base de datos no disponible'
            }), 500
        
        emotion = db_manager.get_facial_emotion_by_id(emotion_id)
        
        if not emotion:
            return jsonify({
                'success': False,
                'message': 'Emoción facial no encontrada'
            }), 404
        
        emotion_data = {
            'id': emotion.id,
            'student_id': emotion.student_id,
            'student_name': emotion.student.full_name if emotion.student else None,
            'emotion_detected': emotion.emotion_detected,
            'confidence_score': emotion.confidence_score,
            'all_emotions': json.loads(emotion.all_emotions) if emotion.all_emotions else {},
            'face_location': json.loads(emotion.face_location) if emotion.face_location else None,
            'image_path': emotion.image_path,
            'image_base64': emotion.image_base64,
            'detection_time': emotion.detection_time.isoformat() if emotion.detection_time else None,
            'notes': emotion.notes,
            'created_at': emotion.created_at.isoformat() if emotion.created_at else None
        }
        
        return jsonify({
            'success': True,
            'data': emotion_data
        })
        
    except Exception as e:
        logger.error(f"Error al obtener emoción facial: {e}")
        return jsonify({
            'success': False,
            'message': f'Error interno: {str(e)}'
        }), 500

@app.route('/cnn-face/detect', methods=['POST'])
def detect_cnn_emotions():
    """Endpoint para detección de emociones faciales usando modelo CNN ResNet50"""
    try:
        data = request.get_json()
        
        if not data or 'image_base64' not in data:
            return jsonify({
                'success': False,
                'message': 'Imagen base64 requerida'
            }), 400
        
        if not cnn_emotion_model:
            return jsonify({
                'success': False,
                'message': 'Modelo CNN ResNet50 no disponible. Entrena el modelo primero.'
            }), 500
        
        # Decodificar imagen
        image = base64_to_image(data['image_base64'])
        if image is None:
            return jsonify({
                'success': False,
                'message': 'Error al decodificar imagen'
            }), 400
        
        # Detectar emociones con CNN
        results = cnn_emotion_model.detect_emotions_in_frame(image)
        
        if not results:
            return jsonify({
                'success': False,
                'message': 'No se detectaron caras o emociones en la imagen'
            }), 400
        
        # Obtener la primera emoción detectada
        emotion_info = results[0]
        
        # Guardar imagen
        image_filename = f"cnn_emotion_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        image_path = os.path.join('uploads', image_filename)
        os.makedirs('uploads', exist_ok=True)
        cv2.imwrite(image_path, image)
        
        # Convertir tipos numpy a tipos nativos de Python para JSON serialization
        face_box = emotion_info.get('face_box')
        if face_box is not None:
            try:
                import numpy as np
                if isinstance(face_box, dict):
                    face_box = {k: int(v) if isinstance(v, (np.integer, int)) else v 
                               for k, v in face_box.items()}
            except Exception as e:
                logger.warning(f"Error convirtiendo face_box: {e}")
                face_box = None
        
        # Convertir all_emotions a tipos nativos
        all_emotions = emotion_info.get('all_emotions', {})
        if all_emotions:
            try:
                import numpy as np
                all_emotions_clean = {}
                for key, value in all_emotions.items():
                    if isinstance(value, (np.integer, np.floating)):
                        all_emotions_clean[key] = float(value)
                    elif isinstance(value, (int, float)):
                        all_emotions_clean[key] = float(value)
                    else:
                        all_emotions_clean[key] = value
                all_emotions = all_emotions_clean
            except Exception as e:
                logger.warning(f"Error convirtiendo all_emotions: {e}")
        
        # Preparar datos para guardar en BD
        student_id = data.get('student_id')  # Opcional: si se reconoce al estudiante
        
        emotion_record_data = {
            'student_id': student_id,
            'emotion_detected': emotion_info.get('dominant_emotion', 'unknown'),
            'confidence_score': float(emotion_info.get('confidence', 0.0)),
            'all_emotions': all_emotions,
            'face_box': face_box,
            'image_path': image_path,
            'image_base64': data.get('image_base64'),  # Guardar para preview
            'model_version': 'resnet50',
            'notes': data.get('notes')
        }
        
        # Guardar en la base de datos
        emotion_record = None
        if db_manager:
            try:
                emotion_record = db_manager.record_cnn_emotion(emotion_record_data)
                logger.info(f"Emoción CNN registrada en BD: {emotion_record.id if emotion_record else 'Error'}")
            except Exception as e:
                logger.error(f"Error guardando emoción CNN en BD: {e}")
        
        return jsonify({
            'success': True,
            'message': 'Emoción detectada con CNN exitosamente',
            'data': {
                'id': emotion_record.id if emotion_record else None,
                'emotion': emotion_info.get('dominant_emotion', 'unknown'),
                'confidence': float(emotion_info.get('confidence', 0.0)),
                'all_emotions': all_emotions,
                'face_box': face_box,
                'image_path': image_path,
                'detection_time': datetime.now().isoformat()
            }
        })
        
    except Exception as e:
        logger.error(f"Error en detección de emociones CNN: {e}")
        return jsonify({
            'success': False,
            'message': f'Error interno: {str(e)}'
        }), 500

@app.route('/analyze_emotion_cnn', methods=['POST'])
def analyze_emotion_cnn():
    """
    Analiza emociones usando el modelo CNN-VGG16
    """
    try:
        data = request.get_json()
        
        if not data or 'image_base64' not in data:
            return jsonify({
                'success': False,
                'error': 'image_base64 es requerido'
            }), 400
        
        # Verificar que el modelo CNN esté disponible
        if cnn_emotion_predictor is None:
            return jsonify({
                'success': False,
                'error': 'Modelo CNN-VGG16 no disponible'
            }), 503
        
        image_base64 = data['image_base64']
        model_type = data.get('model_type', 'custom')
        detect_faces = data.get('detect_faces', True)
        
        logger.info(f"🧠 Analizando emoción con CNN-VGG16 (modelo: {model_type})")
        
        # Actualizar tipo de modelo si es diferente
        if cnn_emotion_predictor.model_type != model_type:
            logger.info(f"Cambiando tipo de modelo de {cnn_emotion_predictor.model_type} a {model_type}")
            # Aquí podrías recargar el modelo si fuera necesario
        
        # Realizar predicción
        start_time = datetime.now()
        result = cnn_emotion_predictor.predict_from_base64(image_base64)
        processing_time = (datetime.now() - start_time).total_seconds() * 1000
        
        if result.get('success', False):
            # Formatear respuesta para compatibilidad con backend Java
            response = {
                'success': True,
                'faces_detected': len(result['predictions']),
                'predictions': result['predictions'],
                'model_info': result['model_info'],
                'processing_time_ms': processing_time
            }
            
            logger.info(f"✅ Análisis CNN completado en {processing_time:.1f}ms")
            logger.info(f"   Rostros detectados: {response['faces_detected']}")
            
            if response['predictions']:
                main_prediction = response['predictions'][0]
                logger.info(f"   Emoción principal: {main_prediction['predicted_emotion']} "
                          f"(confianza: {main_prediction['confidence']:.2%})")
            
            return jsonify(response), 200
        else:
            logger.error(f"❌ Error en predicción CNN: {result.get('error', 'Error desconocido')}")
            return jsonify({
                'success': False,
                'error': result.get('error', 'Error en predicción')
            }), 500
            
    except Exception as e:
        logger.error(f"❌ Error en análisis CNN: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        
        return jsonify({
            'success': False,
            'error': f'Error interno: {str(e)}'
        }), 500

@app.route('/cnn_model_info', methods=['GET'])
def get_cnn_model_info():
    """
    Obtiene información del modelo CNN-VGG16
    """
    try:
        if cnn_emotion_predictor is None:
            return jsonify({
                'success': False,
                'error': 'Modelo CNN-VGG16 no disponible'
            }), 503
        
        model_info = cnn_emotion_predictor.get_model_summary()
        
        return jsonify({
            'success': True,
            'model_info': model_info
        }), 200
        
    except Exception as e:
        logger.error(f"❌ Error obteniendo info del modelo CNN: {e}")
        return jsonify({
            'success': False,
            'error': f'Error interno: {str(e)}'
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """
    Health check de la API
    """
    models_status = {
        'face_recognition': face_model is not None,
        'emotion_detection': emotion_model is not None,
        'cnn_emotion': cnn_emotion_predictor is not None,
        'database': db_manager is not None,
        'voice_fusion': voice_fusion is not None,
        'ollama_client': ollama_client is not None
    }
    
    all_models_loaded = all(models_status.values())
    
    return jsonify({
        'status': 'healthy' if all_models_loaded else 'partial',
        'timestamp': datetime.now().isoformat(),
        'models': models_status,
        'version': '2.0.0',
        'features': [
            'Face Recognition',
            'Emotion Detection (Traditional)',
            'CNN-VGG16 Emotion Analysis',
            'Voice Analysis',
            'Adaptive Questioning'
        ]
    }), 200

if __name__ == '__main__':
    # Inicializar modelos
    if initialize_models():
        logger.info("🚀 Iniciando API Python...")
        app.run(host='0.0.0.0', port=5000, debug=True)
    else:
        logger.error("❌ No se pudieron inicializar los modelos. Saliendo...")
        sys.exit(1)
