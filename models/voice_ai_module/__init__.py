"""
Módulo de Procesamiento de Voz con IA
=====================================

Este módulo proporciona funcionalidades para:
- Captura de audio en tiempo real desde el micrófono
- Transcripción de voz a texto (Speech-to-Text) usando Whisper
- Análisis de emoción por voz (Speech Emotion Recognition) usando HuBERT
- Análisis de sentimiento del texto transcrito
- Fusión de resultados de STT, SER y análisis de texto para análisis completo

Componentes principales:
- recorder: Captura de audio desde micrófono
- stt_whisper: Transcripción usando modelo Whisper
- ser_emotion: Análisis de emoción usando modelo HuBERT
- text_sentiment: Análisis de sentimiento del texto transcrito
- fusion: Combinación de resultados STT, SER y análisis de texto
"""

from .fusion import VoiceAIFusion
from .recorder import AudioRecorder
# from .ser_emotion import VoiceEmotionAnalyzer  # Archivo renombrado a ser_emotion_hurbert_latest.py (no se usa actualmente)
from .ser_emotion_advanced import AdvancedVoiceEmotionAnalyzer
from .stt_whisper import WhisperSTT
from .text_sentiment import TextSentimentAnalyzer

# Si necesitas VoiceEmotionAnalyzer, importa desde ser_emotion_hurbert_latest
# from .ser_emotion_hurbert_latest import VoiceEmotionAnalyzer

__all__ = [
    'AudioRecorder',
    'WhisperSTT',
    # 'VoiceEmotionAnalyzer',  # Comentado porque no se usa actualmente
    'AdvancedVoiceEmotionAnalyzer',
    'TextSentimentAnalyzer',
    'VoiceAIFusion'
]

__version__ = '1.0.0'
