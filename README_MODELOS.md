# 📚 Manual de Usuario - Modelos de IA

Este manual describe todos los modelos de inteligencia artificial utilizados en el sistema de asistencia y reconocimiento de emociones.

## 📋 Tabla de Contenidos

1. [Modelos de Reconocimiento Facial](#modelos-de-reconocimiento-facial)
2. [Modelos de Detección de Emociones](#modelos-de-detección-de-emociones)
3. [Modelos de Reconocimiento de Voz](#modelos-de-reconocimiento-de-voz)
4. [Modelo CNN ResNet50](#modelo-cnn-resnet50)
5. [Configuración e Instalación](#configuración-e-instalación)
6. [Uso de los Modelos](#uso-de-los-modelos)
7. [Solución de Problemas](#solución-de-problemas)

---

## 🎭 Modelos de Reconocimiento Facial

### **FaceRecognitionModel**

**Ubicación:** `models/face_recognition.py`

**Descripción:** Modelo de reconocimiento facial basado en `face_recognition` que identifica estudiantes comparando encodings faciales.

**Características:**
- Detección de caras en imágenes
- Extracción de encodings faciales (128 dimensiones)
- Comparación y reconocimiento de estudiantes
- Registro de nuevas caras de estudiantes

**Uso:**
```python
from models.face_recognition import FaceRecognitionModel

# Inicializar modelo
face_model = FaceRecognitionModel()

# Detectar caras en una imagen
face_locations = face_model.detect_faces(image)

# Reconocer estudiante
result = face_model.recognize_face(image)
# Retorna: {'student_id': '...', 'student_name': '...', 'confidence': 0.95}

# Registrar nueva cara
face_model.add_student_face(student_id, image, face_location)
```

**Archivos relacionados:**
- `models/face_encodings.pkl` - Base de datos de encodings faciales

---

## 😊 Modelos de Detección de Emociones

### **1. EmotionDetectionModel (HOG + Random Forest)**

**Ubicación:** `models/emotion_detection.py`

**Descripción:** Modelo clásico de machine learning que usa características HOG (Histogram of Oriented Gradients) y Random Forest para clasificar emociones.

**Características:**
- Entrenamiento automático si no existe el modelo
- Detección de 6 emociones: Happy, Sad, Angry, Neutral, Surprise, Fear
- Usa dataset en `data-entrenamiento/dataset-emotions/`

**Uso:**
```python
from models.emotion_detection import EmotionDetectionModel

# Inicializar (se entrena automáticamente si no existe)
emotion_model = EmotionDetectionModel()

# Detectar emociones en un frame
emotions = emotion_model.detect_emotions_in_frame(frame)
# Retorna: [{'dominant_emotion': 'happy', 'emotion_confidence': 0.85, ...}]
```

**Archivos relacionados:**
- `models/emotion_model.pkl` - Modelo entrenado
- `data-entrenamiento/dataset-emotions/` - Dataset de entrenamiento

### **2. FacialEmotionDetectionModel (Mejorado)**

**Ubicación:** `models/emotion_face/emotion_detection.py`

**Descripción:** Versión mejorada del modelo de emociones con mejor precisión y características adicionales.

**Características:**
- Mismo enfoque HOG + Random Forest pero optimizado
- Mejor manejo de casos edge
- Métricas de confianza mejoradas

**Uso:**
```python
from models.emotion_face import EmotionDetectionModel

emotion_model = EmotionDetectionModel()
emotions = emotion_model.detect_emotions_in_frame(frame)
```

**Archivos relacionados:**
- `models/emotion_face/emotion_model.pkl` - Modelo entrenado

### **3. ResNet50EmotionModel (CNN Deep Learning)**

**Ubicación:** `models/cnn_emotion_detection/resnet50_emotion_model.py`

**Descripción:** Modelo de deep learning basado en ResNet50 preentrenada en ImageNet, fine-tuned para detección de emociones.

**Características:**
- Arquitectura CNN profunda (ResNet50)
- Transfer learning desde ImageNet
- Detección facial automática con MTCNN
- Mayor precisión que modelos clásicos
- Soporte para 6 emociones: Angry, Happy, Neutral, Sad, Surprise, Ahegao

**Uso:**
```python
from models.cnn_emotion_detection import ResNet50EmotionModel

# Inicializar modelo (requiere modelo entrenado)
cnn_model = ResNet50EmotionModel()

# Detectar emociones
results = cnn_model.detect_emotions_in_frame(frame)
# Retorna: [{
#   'dominant_emotion': 'happy',
#   'confidence': 0.92,
#   'all_emotions': {'happy': 0.92, 'neutral': 0.05, ...},
#   'face_box': {'x': 100, 'y': 150, 'w': 200, 'h': 200}
# }]
```

**Entrenamiento:**
```bash
# Entrenar el modelo CNN
python models/cnn_emotion_detection/train_resnet50_emotion.py
```

**Archivos relacionados:**
- `models/cnn_emotion_detection/emotion_model_resnet50.h5` - Modelo entrenado
- `models/cnn_emotion_detection/model_info.json` - Información del modelo
- `models/cnn_emotion_detection/confusion_matrix.png` - Matriz de confusión
- `models/cnn_emotion_detection/training_history.png` - Historial de entrenamiento

**Prueba con cámara:**
```bash
python models/cnn_emotion_detection/test_resnet50_camera.py
```

---

## 🎤 Modelos de Reconocimiento de Voz

### **WhisperSTT (Speech-to-Text)**

**Ubicación:** `models/voice_ai_module/stt_whisper.py`

**Descripción:** Modelo Whisper de OpenAI para convertir audio a texto.

**Características:**
- Soporte para múltiples idiomas
- Alta precisión en transcripción
- Modelo base (balance entre velocidad y precisión)

**Uso:**
```python
from models.voice_ai_module import WhisperSTT

stt = WhisperSTT()
text = stt.transcribe(audio_file_path)
```

### **AdvancedVoiceEmotionAnalyzer (SER Avanzado)**

**Ubicación:** `models/voice_ai_module/ser_emotion_advanced.py`

**Descripción:** Modelo avanzado de reconocimiento de emociones en voz usando Wav2Vec2 de Audeering.

**Características:**
- Análisis dimensional: Valence, Arousal, Dominance (VAD)
- Conversión a emociones discretas: happy, sad, angry, neutral, fear, surprise, disgust
- Análisis prosódico: pitch (F0), energy, speech rate
- Detección de actividad vocal (VAD)
- Distribución de probabilidades para todas las emociones

**Uso:**
```python
from models.voice_ai_module import AdvancedVoiceEmotionAnalyzer

ser_model = AdvancedVoiceEmotionAnalyzer()
result = ser_model.analyze(audio_file_path)

# Resultado incluye:
# - emotion: emoción dominante
# - confidence: confianza
# - valence, arousal, dominance: dimensiones VAD
# - all_scores: distribución de probabilidades
```

**Salida del modelo:**
```python
{
    'emotion': 'happy',
    'confidence': 0.78,
    'valence': 0.42,
    'arousal': 0.78,
    'dominance': 0.15,
    'all_scores': {
        'happy': 0.78,
        'sad': 0.02,
        'angry': 0.05,
        'neutral': 0.10,
        'fear': 0.03,
        'surprise': 0.01,
        'disgust': 0.01
    }
}
```

### **TextSentimentAnalyzer**

**Ubicación:** `models/voice_ai_module/text_sentiment.py`

**Descripción:** Análisis de sentimiento y emoción en texto transcrito.

**Características:**
- Usa modelos de Hugging Face (pysentimiento, BERT)
- Fallback a análisis básico por keywords
- Detecta sentimiento: positive, negative, neutral
- Detecta emociones en texto

**Uso:**
```python
from models.voice_ai_module import TextSentimentAnalyzer

text_analyzer = TextSentimentAnalyzer()
result = text_analyzer.analyze("Estoy muy feliz hoy")

# Retorna:
# {
#   'sentiment': 'positive',
#   'sentiment_score': 0.85,
#   'emotion': 'joy',
#   'emotion_score': 0.78
# }
```

### **VoiceAIFusion**

**Ubicación:** `models/voice_ai_module/fusion.py`

**Descripción:** Combina resultados de STT, SER y análisis de texto para un análisis completo.

**Uso:**
```python
from models.voice_ai_module import VoiceAIFusion

fusion = VoiceAIFusion()
result = fusion.process(audio_file_path)

# Combina:
# - Transcripción (text)
# - Emoción de voz (voice_emotion, valence, arousal, dominance)
# - Sentimiento de texto (text_sentiment)
# - Emoción de texto (text_emotion)
```

---

## 🤖 Bot Dinámico

### **OllamaClient**

**Ubicación:** `models/bot_dynamic/ollama_client.py`

**Descripción:** Cliente para interactuar con Ollama y generar preguntas adaptativas basadas en emociones.

**Características:**
- Genera preguntas personalizadas según el estado emocional
- Usa modelo deepseek-r1:8b
- Considera dimensiones VAD (valence, arousal, dominance)

**Uso:**
```python
from models.bot_dynamic.ollama_client import OllamaClient

client = OllamaClient()
question = client.generate_adaptive_question(
    text="Estoy triste",
    emotion="sad",
    valence=-0.6,
    arousal=-0.4,
    dominance=-0.5
)
```

---

## ⚙️ Configuración e Instalación

### **Requisitos del Sistema**

- Python 3.10+
- TensorFlow 2.10+ (para CNN)
- PyTorch 2.0+ (para modelos de voz)
- CUDA (opcional, para GPU)

### **Instalación de Dependencias**

```bash
# Dependencias generales
pip install -r requirements.txt

# Dependencias de modelos de voz
pip install -r models/voice_ai_module/requirements.txt

# Dependencias de bot dinámico
pip install -r models/bot_dynamic/requirements.txt

# Dependencias de CNN
pip install -r models/cnn_emotion_detection/requirements.txt
```

### **Configuración de Modelos**

1. **Modelos Clásicos (HOG + Random Forest):**
   - Se entrenan automáticamente al inicializar
   - Requieren dataset en `data-entrenamiento/dataset-emotions/`

2. **Modelo CNN ResNet50:**
   ```bash
   # Entrenar modelo
   python models/cnn_emotion_detection/train_resnet50_emotion.py
   ```

3. **Modelos de Voz:**
   - Se descargan automáticamente la primera vez
   - Requieren conexión a internet

4. **Ollama (Bot Dinámico):**
   ```bash
   # Instalar Ollama
   # Windows: https://ollama.com/download
   # Linux/Mac: curl -fsSL https://ollama.com/install.sh | sh
   
   # Iniciar servicio
   ollama serve
   
   # Descargar modelo
   ollama pull deepseek-r1:8b
   ```

---

## 📖 Uso de los Modelos

### **Ejemplo Completo: Análisis de Voz**

```python
from models.voice_ai_module import VoiceAIFusion

# Inicializar fusión
fusion = VoiceAIFusion()

# Procesar audio
result = fusion.process("audio.wav")

print(f"Texto: {result['text']}")
print(f"Emoción de voz: {result['voice_emotion']}")
print(f"VAD: {result['valence']}, {result['arousal']}, {result['dominance']}")
print(f"Sentimiento de texto: {result['text_sentiment']}")
```

### **Ejemplo Completo: Reconocimiento Facial + Emociones**

```python
from models.face_recognition import FaceRecognitionModel
from models.cnn_emotion_detection import ResNet50EmotionModel
import cv2

# Inicializar modelos
face_model = FaceRecognitionModel()
emotion_model = ResNet50EmotionModel()

# Leer imagen
image = cv2.imread("foto.jpg")

# Reconocer cara
face_result = face_model.recognize_face(image)
print(f"Estudiante: {face_result['student_name']}")

# Detectar emoción
emotion_result = emotion_model.detect_emotions_in_frame(image)
print(f"Emoción: {emotion_result[0]['dominant_emotion']}")
```

---

## 🔧 Solución de Problemas

### **Error: Modelo CNN no encontrado**

```bash
# Entrenar el modelo
python models/cnn_emotion_detection/train_resnet50_emotion.py
```

### **Error: GPU no disponible**

- El modelo funciona en CPU, pero será más lento
- Para usar GPU, instala TensorFlow con soporte GPU:
  ```bash
  pip install tensorflow-gpu
  ```

### **Error: MTCNN no está instalado**

```bash
pip install mtcnn
```

### **Error: Modelos de voz no se descargan**

- Verifica conexión a internet
- Los modelos se descargan automáticamente la primera vez
- Pueden tardar varios minutos

### **Error: Ollama no disponible**

```bash
# Verificar que Ollama esté corriendo
ollama serve

# Verificar modelos disponibles
ollama list
```

### **Memoria insuficiente**

- Reduce el tamaño de batch en entrenamiento
- Usa modelos más pequeños
- Cierra otros programas

---

## 📊 Comparación de Modelos

| Modelo | Precisión | Velocidad | Uso de GPU | Complejidad |
|--------|-----------|----------|------------|-------------|
| HOG + Random Forest | Media | Alta | No | Baja |
| ResNet50 CNN | Alta | Media | Opcional | Alta |
| Wav2Vec2 (Voz) | Alta | Media | Opcional | Alta |
| Whisper STT | Muy Alta | Media | Opcional | Media |

---

## 📝 Notas Importantes

1. **Modelos grandes:** Los modelos de deep learning pueden ser grandes (cientos de MB)
2. **Primera ejecución:** La primera vez puede tardar en descargar modelos
3. **GPU recomendada:** Para mejor rendimiento, usa GPU
4. **Entrenamiento:** Los modelos clásicos se entrenan automáticamente
5. **CNN requiere entrenamiento:** El modelo ResNet50 debe entrenarse manualmente

---

## 🔗 Referencias

- [TensorFlow Documentation](https://www.tensorflow.org/)
- [Hugging Face Transformers](https://huggingface.co/transformers/)
- [OpenAI Whisper](https://github.com/openai/whisper)
- [Ollama](https://ollama.com/)
- [MTCNN](https://github.com/ipazc/mtcnn)

---

**Última actualización:** 2024
**Versión del sistema:** 1.0.0

