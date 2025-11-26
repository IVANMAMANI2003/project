# Módulo de Procesamiento de Voz con IA

Este módulo proporciona funcionalidades completas para el procesamiento de voz con inteligencia artificial, incluyendo transcripción de voz a texto (STT) y análisis de emoción por voz (SER).

**Configurado para idioma español por defecto** 🇪🇸

## 🎯 Características

- **Captura de audio en tiempo real** desde el micrófono
- **Transcripción de voz a texto** usando Whisper (openai/whisper-base)
  - **Idioma español por defecto**
  - Soporte para múltiples idiomas
- **Análisis de emoción por voz** usando HuBERT (superb/hubert-base-superb-er)
- **Fusión inteligente** de resultados STT y SER
- **Procesamiento automático** de audio a 16 kHz mono
- **Sin necesidad de dataset** ni entrenamiento

## 📁 Estructura del Módulo

```
voice_ai_module/
├── __init__.py          # Inicialización del módulo
├── recorder.py          # Captura de audio desde micrófono
├── stt_whisper.py       # Transcripción de voz a texto
├── ser_emotion.py       # Análisis de emoción por voz
├── fusion.py            # Fusión de resultados STT y SER
├── requirements.txt     # Dependencias del módulo
└── README.md           # Este archivo
```

## 🚀 Instalación

### 1. Instalar dependencias

```bash
pip install -r models/voice_ai_module/requirements.txt
```

### 2. Verificar instalación

```bash
python test_voice_ai.py
```

## 📖 Uso Básico

### Ejemplo 1: Captura y procesamiento completo (Español por defecto)

```python
from models.voice_ai_module import AudioRecorder, VoiceAIFusion

# 1. Grabar audio
recorder = AudioRecorder(sample_rate=16000, channels=1)
audio_data = recorder.record(duration=5.0)  # 5 segundos

# 2. Procesar con IA (español por defecto)
fusion = VoiceAIFusion()
result = fusion.process(audio_data, sample_rate=16000)  # Idioma: 'es' por defecto

# 3. Ver resultados
print(f"Texto: {result['transcription']}")
print(f"Emoción: {result['voice_emotion_tone']}")
print(f"Score: {result['tone_score']:.1%}")
```

### Ejemplo 1.1: Especificar otro idioma

```python
# Procesar con otro idioma (ej: inglés)
result = fusion.process(audio_data, sample_rate=16000, language='en')

# O sin especificar idioma (detección automática)
result = fusion.process(audio_data, sample_rate=16000, language=None)
```

### Ejemplo 2: Uso individual de componentes

```python
from models.voice_ai_module import AudioRecorder, WhisperSTT, VoiceEmotionAnalyzer

# Grabar audio
recorder = AudioRecorder()
audio_data = recorder.record(5.0)

# Transcripción (español)
stt = WhisperSTT(model_name="base")
transcription = stt.transcribe(audio_data, sample_rate=16000, language='es')
print(f"Texto: {transcription['text']}")

# Análisis de emoción
ser = VoiceEmotionAnalyzer()
emotion = ser.analyze(audio_data, sample_rate=16000)
print(f"Emoción: {emotion['emotion']}")
```

## 🔧 Componentes

### AudioRecorder

Clase para capturar audio desde el micrófono.

**Métodos principales:**
- `record(duration)`: Graba audio durante la duración especificada
- `record_streaming(duration, chunk_duration)`: Graba en modo streaming
- `audio_to_wav_bytes(audio_data)`: Convierte audio a WAV en memoria
- `normalize_audio(audio_data, target_sample_rate)`: Normaliza audio

### WhisperSTT

Clase para transcripción de voz a texto usando Whisper.

**Métodos principales:**
- `transcribe(audio_data, sample_rate, language='es')`: Transcribe audio
  - `language`: Idioma para transcripción. Por defecto 'es' (español)
- `transcribe_from_bytes(wav_bytes, language='es')`: Transcribe desde bytes WAV
- `get_supported_languages()`: Obtiene idiomas soportados

### VoiceEmotionAnalyzer

Clase para análisis de emoción por voz usando HuBERT.

**Métodos principales:**
- `analyze(audio_data, sample_rate)`: Analiza emoción en audio
- `analyze_from_bytes(wav_bytes)`: Analiza desde bytes WAV
- `get_available_emotions()`: Obtiene emociones disponibles

### VoiceAIFusion

Clase para fusionar resultados de STT y SER.

**Métodos principales:**
- `process(audio_data, sample_rate, language='es')`: Procesa audio completo
  - `language`: Idioma para STT. Por defecto 'es' (español)
- `process_from_bytes(wav_bytes, language='es')`: Procesa desde bytes
- `process_from_file(file_path, language='es')`: Procesa desde archivo

## 📊 Formato de Resultados

El método `process()` retorna un diccionario con la siguiente estructura:

```python
{
    "transcription": "Texto transcrito del audio",
    "voice_emotion_tone": "happy",  # happy, sad, angry, neutral, etc.
    "tone_score": 0.85,  # Score de confianza (0.0 - 1.0)
    "all_tone_scores": {
        "happy": 0.85,
        "sad": 0.10,
        "angry": 0.03,
        "neutral": 0.02
    },
    "combined_emotion": "Análisis combinado de texto y tono",
    "stt_result": {...},  # Resultados completos de STT
    "ser_result": {...}   # Resultados completos de SER
}
```

## 🎤 Emociones Soportadas

El modelo de emoción puede detectar las siguientes emociones:

- **happy**: Alegre, feliz, contento
- **sad**: Triste, melancólico
- **angry**: Enojado, furioso
- **neutral**: Neutral, calmado
- **fear**: Temeroso, ansioso
- **surprise**: Sorprendido, asombrado
- **disgust**: Disgustado, desagradado

## ⚙️ Configuración

### Tasa de muestreo

El módulo está configurado para procesar audio a **16 kHz mono** por defecto. Esto es requerido por los modelos de IA.

### Dispositivos de audio

El módulo detecta automáticamente el dispositivo de entrada por defecto. Para ver dispositivos disponibles:

```python
import sounddevice as sd
print(sd.query_devices())
```

## 🧪 Pruebas

Ejecutar el script de prueba:

```bash
python test_voice_ai.py
```

Este script:
1. Graba 5 segundos de audio desde el micrófono
2. Procesa el audio con STT y SER
3. Muestra los resultados fusionados

## 📝 Notas

- La primera ejecución descargará los modelos de IA (puede tomar varios minutos)
- Los modelos se almacenan en caché para uso posterior
- Se requiere conexión a internet para descargar los modelos inicialmente
- El procesamiento puede ser lento en CPU, se recomienda GPU si está disponible

## 🔍 Troubleshooting

### Error: "No se encontraron dispositivos de audio"
- Verificar que el micrófono esté conectado y funcionando
- Verificar permisos de acceso al micrófono

### Error: "CUDA out of memory"
- Los modelos son grandes, usar CPU si no hay suficiente memoria GPU
- Reducir la duración del audio procesado

### Error: "Model not found"
- Verificar conexión a internet para descargar modelos
- Verificar que las dependencias estén instaladas correctamente

## 📚 Referencias

- [Whisper - OpenAI](https://github.com/openai/whisper)
- [HuBERT - Superb](https://huggingface.co/superb/hubert-base-superb-er)
- [Transformers - Hugging Face](https://huggingface.co/docs/transformers)

## 📄 Licencia

Este módulo es parte del proyecto de sistema de asistencia UPEU.
