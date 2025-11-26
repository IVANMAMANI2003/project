"""
Módulo de Transcripción de Voz a Texto (STT)
============================================

Este módulo utiliza el modelo Whisper de OpenAI para realizar
transcripción de voz a texto (Speech-to-Text).

Modelo utilizado: "openai/whisper-base"

Características:
- Transcripción de audio a texto
- Soporte para múltiples idiomas
- Procesamiento de audio a 16 kHz mono
- Normalización automática del audio
"""

import warnings
from typing import Any, Dict, Optional

import numpy as np
import torch
import whisper

# Suprimir advertencias de transformers
warnings.filterwarnings('ignore')


class WhisperSTT:
    """
    Clase para realizar transcripción de voz a texto usando Whisper.
    
    Atributos:
        model_name (str): Nombre del modelo Whisper a utilizar.
        model: Modelo Whisper cargado.
        device (str): Dispositivo a utilizar ('cuda' o 'cpu').
    """
    
    def __init__(self, model_name: str = "base", device: Optional[str] = None):
        """
        Inicializa el modelo Whisper para STT.
        
        Args:
            model_name (str): Nombre del modelo Whisper.
                             Opciones: "tiny", "base", "small", "medium", "large"
                             Por defecto "base".
            device (str, optional): Dispositivo a utilizar ('cuda' o 'cpu').
                                   Si es None, se detecta automáticamente.
        """
        self.model_name = model_name
        self.device = device if device else ("cuda" if torch.cuda.is_available() else "cpu")
        
        print(f"🔄 Cargando modelo Whisper '{model_name}' en {self.device}...")
        
        try:
            # Cargar modelo Whisper
            self.model = whisper.load_model(model_name, device=self.device)
            print(f"✅ Modelo Whisper '{model_name}' cargado correctamente")
        except Exception as e:
            raise RuntimeError(f"Error al cargar modelo Whisper: {e}")
    
    def transcribe(self, audio_data: np.ndarray, sample_rate: int = 16000, 
                   language: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        Transcribe audio a texto.
        
        Args:
            audio_data (np.ndarray): Array de audio a transcribir.
                                    Debe estar en formato float32, rango [-1, 1].
            sample_rate (int): Tasa de muestreo del audio. Por defecto 16000.
            language (str, optional): Idioma del audio (ej: 'es', 'en').
                                     Si es None, se detecta automáticamente.
            **kwargs: Argumentos adicionales para whisper.transcribe().
        
        Returns:
            dict: Diccionario con los resultados de la transcripción:
                - text: Texto transcrito
                - language: Idioma detectado
                - segments: Lista de segmentos con timestamps
                - confidence: Nivel de confianza (si está disponible)
        """
        # Normalizar audio
        audio_normalized = self._normalize_audio(audio_data, sample_rate)
        
        print(f"📝 Transcribiendo audio ({len(audio_normalized)} muestras)...")
        
        try:
            # Transcribir con Whisper
            result = self.model.transcribe(
                audio_normalized,
                language=language,
                fp16=False,  # Usar float32 para compatibilidad
                **kwargs
            )
            
            # Extraer información relevante
            transcription_result = {
                'text': result.get('text', '').strip(),
                'language': result.get('language', 'unknown'),
                'segments': result.get('segments', []),
            }
            
            # Calcular confianza promedio si hay segmentos
            if transcription_result['segments']:
                confidences = [seg.get('no_speech_prob', 0) for seg in transcription_result['segments']]
                avg_no_speech_prob = np.mean(confidences) if confidences else 0.0
                transcription_result['confidence'] = 1.0 - avg_no_speech_prob
            else:
                transcription_result['confidence'] = 0.0
            
            print(f"✅ Transcripción completada: '{transcription_result['text'][:50]}...'")
            
            return transcription_result
            
        except Exception as e:
            raise RuntimeError(f"Error al transcribir audio: {e}")
    
    def transcribe_from_bytes(self, wav_bytes: bytes, **kwargs) -> Dict[str, Any]:
        """
        Transcribe audio desde bytes WAV.
        
        Args:
            wav_bytes (bytes): Datos WAV en formato bytes.
            **kwargs: Argumentos adicionales para transcribe().
        
        Returns:
            dict: Resultados de la transcripción.
        """
        import io

        import soundfile as sf

        # Leer audio desde bytes
        audio_data, sample_rate = sf.read(io.BytesIO(wav_bytes))
        
        return self.transcribe(audio_data, sample_rate, **kwargs)
    
    def _normalize_audio(self, audio_data: np.ndarray, sample_rate: int) -> np.ndarray:
        """
        Normaliza el audio para Whisper (16 kHz mono, float32, rango [-1, 1]).
        
        Args:
            audio_data (np.ndarray): Audio a normalizar.
            sample_rate (int): Tasa de muestreo actual.
        
        Returns:
            np.ndarray: Audio normalizado.
        """
        import librosa

        # Convertir a mono si es estéreo
        if audio_data.ndim > 1:
            audio_data = np.mean(audio_data, axis=1)
        
        # Asegurar que sea float32
        if audio_data.dtype != np.float32:
            if audio_data.dtype == np.int16:
                audio_data = audio_data.astype(np.float32) / 32768.0
            elif audio_data.dtype == np.int32:
                audio_data = audio_data.astype(np.float32) / 2147483648.0
            else:
                audio_data = audio_data.astype(np.float32)
        
        # Resamplear a 16 kHz si es necesario
        if sample_rate != 16000:
            audio_data = librosa.resample(
                audio_data,
                orig_sr=sample_rate,
                target_sr=16000
            )
        
        # Normalizar a rango [-1, 1]
        max_val = np.abs(audio_data).max()
        if max_val > 0:
            audio_data = audio_data / max_val
        
        return audio_data
    
    def get_supported_languages(self) -> list:
        """
        Obtiene la lista de idiomas soportados por el modelo.
        
        Returns:
            list: Lista de códigos de idioma soportados.
        """
        return list(whisper.tokenizer.LANGUAGES.keys())
