"""
Módulo de Captura de Audio
===========================

Este módulo proporciona funcionalidades para capturar audio desde el micrófono
en tiempo real y convertirlo a formato WAV en memoria.

Características:
- Captura de audio en tiempo real
- Conversión automática a WAV en memoria
- Normalización a 16 kHz mono
- Soporte para diferentes duraciones de grabación
"""

import io
from typing import Optional, Tuple

import numpy as np
import sounddevice as sd
import soundfile as sf


class AudioRecorder:
    """
    Clase para capturar audio desde el micrófono y convertirlo a WAV en memoria.
    
    Atributos:
        sample_rate (int): Tasa de muestreo del audio (Hz). Por defecto 16000.
        channels (int): Número de canales (1 = mono, 2 = estéreo). Por defecto 1.
        dtype (str): Tipo de datos del audio. Por defecto 'float32'.
    """
    
    def __init__(self, sample_rate: int = 16000, channels: int = 1, dtype: str = 'float32'):
        """
        Inicializa el grabador de audio.
        
        Args:
            sample_rate (int): Tasa de muestreo en Hz. Por defecto 16000 (16 kHz).
            channels (int): Número de canales. 1 = mono, 2 = estéreo. Por defecto 1.
            dtype (str): Tipo de datos. Por defecto 'float32'.
        """
        self.sample_rate = sample_rate
        self.channels = channels
        self.dtype = dtype
        
        # Verificar dispositivos de audio disponibles
        self._check_audio_devices()
    
    def _check_audio_devices(self):
        """
        Verifica que haya dispositivos de audio disponibles.
        
        Raises:
            RuntimeError: Si no hay dispositivos de audio disponibles.
        """
        devices = sd.query_devices()
        if len(devices) == 0:
            raise RuntimeError("No se encontraron dispositivos de audio disponibles")
        
        # Obtener dispositivo por defecto
        default_input = sd.query_devices(kind='input')
        print(f"🎤 Dispositivo de entrada por defecto: {default_input['name']}")
    
    def record(self, duration: float) -> np.ndarray:
        """
        Graba audio desde el micrófono durante la duración especificada.
        
        Args:
            duration (float): Duración de la grabación en segundos.
            
        Returns:
            np.ndarray: Array de numpy con el audio grabado.
                       Shape: (num_samples, channels)
        """
        print(f"🎙️  Grabando audio durante {duration} segundos...")
        
        try:
            # Grabar audio
            audio_data = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype=self.dtype
            )
            
            # Esperar a que termine la grabación
            sd.wait()
            
            print(f"✅ Audio grabado: {audio_data.shape[0]} muestras, {audio_data.shape[1]} canales")
            
            return audio_data
            
        except Exception as e:
            raise RuntimeError(f"Error al grabar audio: {e}")
    
    def record_streaming(self, duration: float, chunk_duration: float = 0.5) -> np.ndarray:
        """
        Graba audio en modo streaming (por chunks) para mejor rendimiento.
        
        Args:
            duration (float): Duración total de la grabación en segundos.
            chunk_duration (float): Duración de cada chunk en segundos. Por defecto 0.5.
            
        Returns:
            np.ndarray: Array de numpy con el audio grabado concatenado.
        """
        print(f"🎙️  Grabando audio en streaming durante {duration} segundos...")
        
        chunks = []
        num_chunks = int(duration / chunk_duration)
        samples_per_chunk = int(chunk_duration * self.sample_rate)
        
        try:
            for i in range(num_chunks):
                chunk = sd.rec(
                    samples_per_chunk,
                    samplerate=self.sample_rate,
                    channels=self.channels,
                    dtype=self.dtype
                )
                sd.wait()
                chunks.append(chunk)
                print(f"   Chunk {i+1}/{num_chunks} grabado", end='\r')
            
            # Concatenar todos los chunks
            audio_data = np.concatenate(chunks, axis=0)
            
            print(f"\n✅ Audio grabado en streaming: {audio_data.shape[0]} muestras")
            
            return audio_data
            
        except Exception as e:
            raise RuntimeError(f"Error al grabar audio en streaming: {e}")
    
    def audio_to_wav_bytes(self, audio_data: np.ndarray) -> bytes:
        """
        Convierte un array de audio a formato WAV en memoria (bytes).
        
        Args:
            audio_data (np.ndarray): Array de audio a convertir.
            
        Returns:
            bytes: Datos WAV en formato bytes.
        """
        # Asegurar que el audio esté en el formato correcto
        if audio_data.ndim == 1:
            # Si es mono 1D, convertir a 2D
            audio_data = audio_data.reshape(-1, 1)
        
        # Normalizar a rango [-1, 1] si es necesario
        if audio_data.dtype != np.float32:
            if audio_data.dtype == np.int16:
                audio_data = audio_data.astype(np.float32) / 32768.0
            elif audio_data.dtype == np.int32:
                audio_data = audio_data.astype(np.float32) / 2147483648.0
            else:
                audio_data = audio_data.astype(np.float32)
        
        # Asegurar que esté en rango [-1, 1]
        max_val = np.abs(audio_data).max()
        if max_val > 1.0:
            audio_data = audio_data / max_val
        
        # Crear buffer en memoria
        wav_buffer = io.BytesIO()
        
        # Escribir WAV al buffer
        sf.write(
            wav_buffer,
            audio_data,
            self.sample_rate,
            format='WAV',
            subtype='PCM_16'
        )
        
        # Obtener bytes
        wav_bytes = wav_buffer.getvalue()
        wav_buffer.close()
        
        return wav_bytes
    
    def normalize_audio(self, audio_data: np.ndarray, target_sample_rate: int = 16000) -> np.ndarray:
        """
        Normaliza el audio a la tasa de muestreo objetivo y formato mono.
        
        Args:
            audio_data (np.ndarray): Audio a normalizar.
            target_sample_rate (int): Tasa de muestreo objetivo. Por defecto 16000.
            
        Returns:
            np.ndarray: Audio normalizado.
        """
        import librosa

        # Convertir a mono si es estéreo
        if audio_data.ndim > 1 and audio_data.shape[1] > 1:
            audio_data = np.mean(audio_data, axis=1)
        
        # Si la tasa de muestreo es diferente, resamplear
        if self.sample_rate != target_sample_rate:
            audio_data = librosa.resample(
                audio_data,
                orig_sr=self.sample_rate,
                target_sr=target_sample_rate
            )
        
        return audio_data.astype(np.float32)
    
    def get_audio_info(self, audio_data: np.ndarray) -> dict:
        """
        Obtiene información sobre el audio grabado.
        
        Args:
            audio_data (np.ndarray): Audio a analizar.
            
        Returns:
            dict: Diccionario con información del audio.
        """
        duration = audio_data.shape[0] / self.sample_rate
        channels = audio_data.shape[1] if audio_data.ndim > 1 else 1
        
        return {
            'duration': duration,
            'sample_rate': self.sample_rate,
            'channels': channels,
            'samples': audio_data.shape[0],
            'dtype': str(audio_data.dtype),
            'shape': audio_data.shape
        }
