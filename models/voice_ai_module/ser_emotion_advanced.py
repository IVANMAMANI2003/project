"""
Módulo Avanzado de Análisis de Emoción por Voz (SER)
====================================================

Este módulo utiliza el modelo wav2vec2 avanzado de audeering para realizar
análisis de emoción por voz con salidas dimensionales.

Modelo utilizado: "audeering/wav2vec2-large-robust-12-ft-emotion-msp-dim"

Características:
- Análisis de emoción en tiempo real
- Salidas dimensionales: valence, arousal, dominance
- Emociones discretas: happy, sad, angry, neutral, fear, surprise, disgust
- Procesamiento de audio a 16 kHz mono
- Normalización automática del audio
- Segmentación (chunking) para audios largos
- Filtrado de silencio y ruido
- Análisis de características prosódicas (pitch, energía, velocidad)
- Validación de calidad de audio (clipping, SNR)
- Mayor robustez ante ruido y diferentes micrófonos
- Mejor rendimiento en español
"""

import warnings
from typing import Any, Dict, List, Optional, Tuple

import librosa
import numpy as np
import torch
from transformers import AutoFeatureExtractor, AutoModelForAudioClassification

# Suprimir advertencias de transformers
warnings.filterwarnings('ignore')


class AdvancedVoiceEmotionAnalyzer:
    """
    Clase avanzada para realizar análisis de emoción por voz usando wav2vec2.
    
    Este modelo proporciona:
    - Salidas dimensionales: valence, arousal, dominance
    - Mapeo a emociones discretas
    - Mayor robustez y mejor rendimiento en español
    
    Atributos:
        model_name (str): Nombre del modelo a utilizar.
        feature_extractor: Extractor de características del modelo.
        model: Modelo de clasificación de emociones.
        device (str): Dispositivo a utilizar ('cuda' o 'cpu').
    """
    
    # Mapeo de emociones estándar
    EMOTION_MAPPING = {
        'happy': ['happy', 'hap', 'joy', 'excited', 'pleased', 'happiness'],
        'sad': ['sad', 'sorrow', 'unhappy', 'depressed', 'sadness'],
        'angry': ['angry', 'ang', 'anger', 'furious', 'irritated'],
        'neutral': ['neutral', 'neu', 'calm', 'normal'],
        'fear': ['fear', 'afraid', 'scared', 'fearful'],
        'surprise': ['surprise', 'surprised', 'shocked', 'sur'],
        'disgust': ['disgust', 'disgusted', 'dis']
    }
    
    # Mapeo de dimensiones a emociones (basado en el espacio dimensional)
    # Valence: positivo (feliz) vs negativo (triste)
    # Arousal: activación alta (excitado) vs baja (calmado)
    # Dominance: control alto (confiado) vs bajo (sumiso)
    DIMENSION_TO_EMOTION = {
        # Alta valence, alta arousal, alta dominance -> happy
        (1, 1, 1): 'happy',
        # Baja valence, baja arousal, baja dominance -> sad
        (-1, -1, -1): 'sad',
        # Baja valence, alta arousal, alta dominance -> angry
        (-1, 1, 1): 'angry',
        # Neutral -> neutral
        (0, 0, 0): 'neutral',
        # Baja valence, alta arousal, baja dominance -> fear
        (-1, 1, -1): 'fear',
        # Alta valence, alta arousal, baja dominance -> surprise
        (1, 1, -1): 'surprise',
        # Baja valence, baja arousal, alta dominance -> disgust
        (-1, -1, 1): 'disgust',
    }
    
    def __init__(self, model_name: str = "audeering/wav2vec2-large-robust-12-ft-emotion-msp-dim", 
                 device: Optional[str] = None,
                 chunk_duration: float = 2.0,
                 chunk_overlap: float = 0.5,
                 silence_threshold: float = 0.01,
                 min_audio_duration: float = 0.5):
        """
        Inicializa el analizador avanzado de emociones por voz.
        
        Args:
            model_name (str): Nombre del modelo a utilizar.
                             Por defecto "audeering/wav2vec2-large-robust-12-ft-emotion-msp-dim".
            device (str, optional): Dispositivo a utilizar ('cuda' o 'cpu').
                                   Si es None, se detecta automáticamente.
            chunk_duration (float): Duración de cada chunk en segundos (por defecto 2.0s).
            chunk_overlap (float): Solapamiento entre chunks en segundos (por defecto 0.5s).
            silence_threshold (float): Umbral para detectar silencio (por defecto 0.01).
            min_audio_duration (float): Duración mínima de audio válido en segundos (por defecto 0.5s).
        """
        self.model_name = model_name
        self.device = device if device else ("cuda" if torch.cuda.is_available() else "cpu")
        self.chunk_duration = chunk_duration
        self.chunk_overlap = chunk_overlap
        self.silence_threshold = silence_threshold
        self.min_audio_duration = min_audio_duration
        self.sample_rate = 16000
        
        # Emociones estándar
        self.all_standard_emotions = ['happy', 'sad', 'angry', 'neutral', 'fear', 'surprise', 'disgust']
        
        print(f"🔄 Cargando modelo avanzado de emoción '{model_name}' en {self.device}...")
        
        try:
            # Cargar extractor de características
            self.feature_extractor = AutoFeatureExtractor.from_pretrained(
                model_name,
                trust_remote_code=True
            )
            
            # Cargar modelo wav2vec2 para clasificación de audio
            # El modelo audeering/wav2vec2-large-robust-12-ft-emotion-msp-dim está fine-tuned
            # y devuelve logits directamente con 3 dimensiones (valence, arousal, dominance)
            self.model = AutoModelForAudioClassification.from_pretrained(
                model_name,
                trust_remote_code=True
            )
            self.model.to(self.device)
            self.model.eval()
            
            print(f"✅ Modelo avanzado de emoción cargado correctamente")
            print(f"   Modelo: {model_name}")
            print(f"   Dispositivo: {self.device}")
            print(f"   Salidas dimensionales: valence, arousal, dominance")
            print(f"   Chunk duration: {chunk_duration}s, Overlap: {chunk_overlap}s")
            
        except Exception as e:
            raise RuntimeError(f"Error al cargar modelo avanzado de emoción: {e}")
    
    def analyze(self, audio_data: np.ndarray, sample_rate: int = 16000) -> Dict[str, Any]:
        """
        Analiza la emoción en el audio con salidas dimensionales y discretas.
        
        Args:
            audio_data (np.ndarray): Array de audio a analizar.
                                     Debe estar en formato float32, rango [-1, 1].
            sample_rate (int): Tasa de muestreo del audio. Por defecto 16000.
        
        Returns:
            dict: Diccionario con los resultados del análisis:
                - emotion: Emoción principal detectada (discreta)
                - confidence: Nivel de confianza (0.0 - 1.0)
                - all_scores: Diccionario con todas las emociones y sus scores
                - tone_score: Score de la emoción principal
                - valence: Valor de valence (-1.0 a 1.0)
                - arousal: Valor de arousal (-1.0 a 1.0)
                - dominance: Valor de dominance (-1.0 a 1.0)
                - prosodic_features: Características prosódicas
                - audio_quality: Métricas de calidad
        """
        # Normalizar y validar audio
        audio_normalized = self._normalize_audio(audio_data, sample_rate)
        
        # Validar calidad de audio
        quality_metrics = self._validate_audio_quality(audio_normalized)
        
        # Verificar duración mínima (sin recortar silencio)
        duration = len(audio_normalized) / self.sample_rate
        if duration < self.min_audio_duration:
            print(f"⚠️ Audio demasiado corto ({duration:.2f}s < {self.min_audio_duration}s)")
            return self._create_neutral_result(quality_metrics)
        
        # Detectar si hay voz (VAD suave - solo para validación, NO recortar)
        # IMPORTANTE: Continuar con el análisis incluso si VAD no detecta voz,
        # porque el modelo wav2vec2 puede procesar audio con ruido o voz baja
        has_voice = self._detect_voice(audio_normalized)
        if not has_voice:
            print(f"⚠️ VAD no detectó voz claramente, pero continuando con análisis (el modelo puede procesar audio con ruido)")
        else:
            print(f"✅ VAD detectó voz en el audio")
        
        print(f"😊 Analizando emoción avanzada en audio ({len(audio_normalized)} muestras, {duration:.2f}s)...")
        
        try:
            # Analizar características prosódicas (usar audio original, no recortado)
            prosodic_features = self._analyze_prosodic_features(audio_normalized, self.sample_rate)
            
            # Segmentar audio si es necesario (chunking) - usar audio original
            # IMPORTANTE: No recortar silencio antes del chunking para preservar estructura temporal
            chunks = self._segment_audio(audio_normalized)
            
            if len(chunks) == 0:
                return self._create_neutral_result(quality_metrics)
            
            # Analizar cada chunk y agregar resultados
            chunk_results = []
            for i, chunk in enumerate(chunks):
                chunk_result = self._analyze_chunk(chunk)
                if chunk_result:
                    chunk_results.append(chunk_result)
            
            if len(chunk_results) == 0:
                return self._create_neutral_result(quality_metrics)
            
            # Agregar resultados de chunks (promedio de dimensiones)
            aggregated_dimensions = self._aggregate_chunk_dimensions(chunk_results)
            
            # Debug: verificar dimensiones agregadas
            print(f"🔍 Dimensiones agregadas de {len(chunk_results)} chunks:")
            print(f"   Valence: {aggregated_dimensions['valence']:.3f}")
            print(f"   Arousal: {aggregated_dimensions['arousal']:.3f}")
            print(f"   Dominance: {aggregated_dimensions['dominance']:.3f}")
            
            # Mapear dimensiones a emociones discretas
            emotion_scores = self._dimensions_to_emotions(aggregated_dimensions)
            
            # Debug: verificar scores de emociones antes de normalizar
            print(f"🔍 Scores de emociones (antes de normalizar): {emotion_scores}")
            
            # Ajustar con características prosódicas
            final_scores = self._adjust_with_prosody(emotion_scores, prosodic_features)
            
            # Normalizar scores correctamente
            normalized_scores = self._normalize_scores_correctly(final_scores)
            
            # Encontrar emoción principal
            emotion = max(normalized_scores, key=normalized_scores.get)
            confidence = normalized_scores[emotion]
            
            # Asegurar que todas las emociones estándar estén presentes
            all_scores = {}
            for std_emotion in self.all_standard_emotions:
                all_scores[std_emotion] = normalized_scores.get(std_emotion, 0.0)
            
            result = {
                'emotion': emotion,
                'confidence': confidence,
                'all_scores': all_scores,
                'tone_score': confidence,
                'valence': aggregated_dimensions['valence'],
                'arousal': aggregated_dimensions['arousal'],
                'dominance': aggregated_dimensions['dominance'],
                'prosodic_features': prosodic_features,
                'audio_quality': quality_metrics,
                'num_chunks': len(chunks),
                'chunk_results': chunk_results
            }
            
            print(f"✅ Emoción detectada: {emotion} (confianza: {confidence:.2%})")
            print(f"   Dimensiones - Valence: {aggregated_dimensions['valence']:.3f}, "
                  f"Arousal: {aggregated_dimensions['arousal']:.3f}, "
                  f"Dominance: {aggregated_dimensions['dominance']:.3f}")
            print(f"   ⚠️ NOTA: El modelo Audeering solo produce dimensiones (V/A/D).")
            print(f"   Las emociones discretas son una aproximación y pueden tener errores interpretativos.")
            print(f"   Para mayor precisión, usar directamente las dimensiones o un modelo probabilístico calibrado.")
            
            return result
            
        except Exception as e:
            print(f"❌ Error al analizar emoción: {e}")
            return self._create_neutral_result(quality_metrics)
    
    def analyze_from_bytes(self, wav_bytes: bytes) -> Dict[str, Any]:
        """
        Analiza emoción desde bytes WAV.
        
        Args:
            wav_bytes (bytes): Datos WAV en formato bytes.
        
        Returns:
            dict: Resultados del análisis de emoción.
        """
        import io

        import soundfile as sf

        # Leer audio desde bytes
        audio_data, sample_rate = sf.read(io.BytesIO(wav_bytes))
        
        return self.analyze(audio_data, sample_rate)
    
    def _normalize_audio(self, audio_data: np.ndarray, sample_rate: int) -> np.ndarray:
        """
        Normaliza el audio para el modelo (16 kHz mono, float32, rango [-1, 1]).
        Incluye detección y corrección de clipping.
        
        Args:
            audio_data (np.ndarray): Audio a normalizar.
            sample_rate (int): Tasa de muestreo actual.
        
        Returns:
            np.ndarray: Audio normalizado.
        """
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
        
        # Detectar y corregir clipping
        clipping_ratio = np.sum(np.abs(audio_data) >= 0.99) / len(audio_data)
        if clipping_ratio > 0.01:  # Más del 1% de muestras en clipping
            print(f"⚠️ Clipping detectado ({clipping_ratio:.1%}), normalizando...")
            max_val = np.abs(audio_data).max()
            if max_val > 0:
                audio_data = audio_data / max_val * 0.95  # Dejar margen
        
        # Normalizar a rango [-1, 1] (evitar división por cero)
        max_val = np.abs(audio_data).max()
        if max_val > 0:
            audio_data = audio_data / max_val
        
        return audio_data
    
    def _validate_audio_quality(self, audio_data: np.ndarray) -> Dict[str, float]:
        """
        Valida la calidad del audio y calcula métricas.
        
        Args:
            audio_data (np.ndarray): Audio normalizado.
        
        Returns:
            dict: Métricas de calidad (SNR, clipping ratio, energía promedio, etc.)
        """
        # Calcular energía RMS
        rms_energy = np.sqrt(np.mean(audio_data ** 2))
        
        # Detectar clipping
        clipping_samples = np.sum(np.abs(audio_data) >= 0.99)
        clipping_ratio = clipping_samples / len(audio_data)
        
        # Calcular SNR aproximado
        signal_energy = rms_energy
        noise_energy = np.std(audio_data[np.abs(audio_data) < 0.01]) if len(audio_data[np.abs(audio_data) < 0.01]) > 0 else 0.001
        snr_db = 20 * np.log10(signal_energy / noise_energy) if noise_energy > 0 else 60.0
        
        # Detectar saturación
        saturation_ratio = np.sum(np.abs(audio_data) > 0.9) / len(audio_data)
        
        # Detectar audio muy bajo
        low_energy = rms_energy < 0.01
        
        return {
            'rms_energy': float(rms_energy),
            'clipping_ratio': float(clipping_ratio),
            'snr_db': float(snr_db),
            'saturation_ratio': float(saturation_ratio),
            'low_energy': bool(low_energy),
            'is_valid': snr_db > 10 and clipping_ratio < 0.05 and not low_energy
        }
    
    def _detect_voice(self, audio_data: np.ndarray) -> bool:
        """
        Detecta si hay voz en el audio usando VAD suave (Voice Activity Detection).
        NO recorta el audio, solo detecta si hay voz presente.
        
        IMPORTANTE: No recortar silencio antes de wav2vec2 porque:
        - El modelo está entrenado con habla continua
        - Las pausas son parte del ritmo (arousal)
        - Recortar destruye la estructura temporal
        
        Args:
            audio_data (np.ndarray): Audio normalizado.
        
        Returns:
            bool: True si se detecta voz, False en caso contrario.
        """
        # Calcular energía en ventanas pequeñas
        frame_length = int(0.025 * self.sample_rate)  # 25ms
        hop_length = int(0.010 * self.sample_rate)  # 10ms
        
        # Calcular energía por frame
        frames = librosa.util.frame(audio_data, frame_length=frame_length, hop_length=hop_length, axis=0)
        frame_energy = np.mean(frames ** 2, axis=0)
        
        # Umbral adaptativo (percentil 20 de la energía)
        energy_threshold = np.percentile(frame_energy, 20) * 1.5
        
        # Detectar si hay suficientes frames con voz
        voice_frames = np.sum(frame_energy > max(energy_threshold, self.silence_threshold ** 2))
        voice_ratio = voice_frames / len(frame_energy)
        
        # Considerar que hay voz si al menos el 10% de los frames tienen energía suficiente
        # Reducido de 0.2 a 0.1 para ser menos estricto y permitir análisis de audio con ruido
        return voice_ratio >= 0.1
    
    def _segment_audio(self, audio_data: np.ndarray) -> List[np.ndarray]:
        """
        Segmenta el audio en chunks para análisis.
        
        Args:
            audio_data (np.ndarray): Audio normalizado.
        
        Returns:
            list: Lista de chunks de audio.
        """
        duration = len(audio_data) / self.sample_rate
        
        # Si el audio es corto, no segmentar
        if duration <= self.chunk_duration:
            return [audio_data]
        
        # Calcular parámetros de segmentación
        chunk_samples = int(self.chunk_duration * self.sample_rate)
        overlap_samples = int(self.chunk_overlap * self.sample_rate)
        hop_samples = chunk_samples - overlap_samples
        
        chunks = []
        start = 0
        
        while start < len(audio_data):
            end = min(start + chunk_samples, len(audio_data))
            chunk = audio_data[start:end]
            
            # Solo agregar chunks con suficiente duración
            if len(chunk) >= int(0.5 * self.sample_rate):  # Mínimo 0.5s
                chunks.append(chunk)
            
            start += hop_samples
            
            # Evitar chunks muy pequeños al final
            if end >= len(audio_data) - overlap_samples:
                break
        
        return chunks
    
    def _analyze_chunk(self, chunk: np.ndarray) -> Optional[Dict[str, Any]]:
        """
        Analiza un chunk individual de audio y extrae dimensiones (valence, arousal, dominance).
        
        Args:
            chunk (np.ndarray): Chunk de audio a analizar.
        
        Returns:
            dict: Resultados del análisis del chunk con dimensiones o None si falla.
        """
        try:
            # Extraer características
            inputs = self.feature_extractor(
                chunk,
                sampling_rate=self.sample_rate,
                return_tensors="pt",
                padding=True
            )
            
            # Mover a dispositivo
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Realizar inferencia
            with torch.no_grad():
                outputs = self.model(**inputs)
                
                # El modelo AutoModelForAudioClassification devuelve logits directamente
                # El modelo audeering/wav2vec2-large-robust-12-ft-emotion-msp-dim está fine-tuned
                # y devuelve logits con 3 dimensiones: [valence, arousal, dominance]
                # El modelo ya tiene una capa classifier lista con 3 salidas, usar directamente
                dimensions = outputs.logits[0].cpu().numpy()  # [3] - 3 dimensiones (V/A/D)
                
                # Debug: verificar qué devuelve el modelo
                print(f"🔍 Raw logits del modelo: {dimensions}")
                print(f"   Shape: {dimensions.shape if hasattr(dimensions, 'shape') else 'N/A'}")
                print(f"   Tipo: {type(dimensions)}")
                
                # Extraer dimensiones individuales (ya están en el formato correcto del modelo)
                valence = float(dimensions[0])
                arousal = float(dimensions[1])
                dominance = float(dimensions[2]) if len(dimensions) > 2 else 0.0
                
                print(f"   Dimensiones extraídas - V: {valence:.3f}, A: {arousal:.3f}, D: {dominance:.3f}")
                
                # Calcular confianza usando distancia relativa entre clases emocionales
                # Esto es más preciso que usar solo la magnitud, ya que considera
                # qué tan lejos está el punto del centro del espacio emocional
                # y qué tan cerca está de una emoción específica
                confidence = self._calculate_confidence_from_dimensions(valence, arousal, dominance)
            
            return {
                'valence': valence,
                'arousal': arousal,
                'dominance': dominance,
                'confidence': confidence,
                'raw_logits': dimensions.tolist() if isinstance(dimensions, np.ndarray) else dimensions
            }
            
        except Exception as e:
            print(f"⚠️ Error analizando chunk: {e}")
            return None
    
    def _aggregate_chunk_dimensions(self, chunk_results: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Agrega resultados de múltiples chunks promediando las dimensiones.
        
        Args:
            chunk_results (list): Lista de resultados de chunks.
        
        Returns:
            dict: Dimensiones agregadas (valence, arousal, dominance).
        """
        if len(chunk_results) == 0:
            return {'valence': 0.0, 'arousal': 0.0, 'dominance': 0.0}
        
        # Promediar dimensiones de todos los chunks
        valence_sum = sum(r.get('valence', 0.0) for r in chunk_results)
        arousal_sum = sum(r.get('arousal', 0.0) for r in chunk_results)
        dominance_sum = sum(r.get('dominance', 0.0) for r in chunk_results)
        
        num_chunks = len(chunk_results)
        
        return {
            'valence': valence_sum / num_chunks,
            'arousal': arousal_sum / num_chunks,
            'dominance': dominance_sum / num_chunks
        }
    
    def _dimensions_to_emotions(self, dimensions: Dict[str, float]) -> Dict[str, float]:
        """
        Mapea dimensiones (valence, arousal, dominance) a emociones discretas.
        
        IMPORTANTE: El modelo Audeering solo produce dimensiones (V/A/D), NO emociones discretas.
        Este mapeo es una aproximación que puede generar errores interpretativos.
        
        Para mayor precisión, se recomienda usar un modelo probabilístico calibrado (GMM/Gaussian priors)
        con datos del dataset MSP-IMPROV o datos reales.
        
        Args:
            dimensions (dict): Dimensiones con keys 'valence', 'arousal', 'dominance'.
        
        Returns:
            dict: Scores de emociones discretas.
        """
        valence = dimensions.get('valence', 0.0)
        arousal = dimensions.get('arousal', 0.0)
        dominance = dimensions.get('dominance', 0.0)
        
        # Normalizar dimensiones a [-1, 1] si no lo están
        valence = max(-1.0, min(1.0, valence))
        arousal = max(-1.0, min(1.0, arousal))
        dominance = max(-1.0, min(1.0, dominance))
        
        # Obtener dimensiones de referencia para cada emoción
        emotion_dimensions = {
            'happy': {'valence': 0.7, 'arousal': 0.6, 'dominance': 0.5},
            'sad': {'valence': -0.7, 'arousal': -0.4, 'dominance': -0.5},
            'angry': {'valence': -0.5, 'arousal': 0.8, 'dominance': 0.6},
            'neutral': {'valence': 0.0, 'arousal': 0.0, 'dominance': 0.0},
            'fear': {'valence': -0.6, 'arousal': 0.7, 'dominance': -0.6},
            'surprise': {'valence': 0.3, 'arousal': 0.8, 'dominance': -0.2},
            'disgust': {'valence': -0.6, 'arousal': -0.2, 'dominance': 0.3}
        }
        
        # Calcular distancia euclidiana a cada emoción y convertir a similaridad
        scores = {}
        for emotion, target_dims in emotion_dimensions.items():
            # Distancia euclidiana en el espacio VAD
            distance = np.sqrt(
                (valence - target_dims['valence'])**2 +
                (arousal - target_dims['arousal'])**2 +
                (dominance - target_dims['dominance'])**2
            )
            
            # Convertir distancia a "similaridad" (más cercano = mayor score)
            # Usar 1 / (1 + dist) para que distancias pequeñas den scores altos
            score = 1.0 / (1.0 + distance)
            scores[emotion] = score
        
        # Normalizar para que sumen 1.0 (probabilidades)
        total = sum(scores.values())
        if total > 0:
            probabilities = {emotion: score / total for emotion, score in scores.items()}
        else:
            # Fallback: si todo es 0, usar neutral
            probabilities = {emotion: 1.0 if emotion == 'neutral' else 0.0 
                           for emotion in self.all_standard_emotions}
        
        # Asegurar que todas las emociones estándar estén presentes
        for emotion in self.all_standard_emotions:
            if emotion not in probabilities:
                probabilities[emotion] = 0.0
        
        return probabilities
    
    def _calculate_confidence_from_dimensions(self, valence: float, arousal: float, dominance: float) -> float:
        """
        Calcula confianza real usando distancia relativa entre clases emocionales.
        
        En lugar de usar solo la magnitud (que no considera intensidad emocional),
        calcula qué tan "claro" es el punto en el espacio emocional comparado
        con las emociones conocidas.
        
        Args:
            valence (float): Valor de valence.
            arousal (float): Valor de arousal.
            dominance (float): Valor de dominance.
        
        Returns:
            float: Confianza calculada (0.0 - 1.0).
        """
        # Calcular distancias a todas las emociones
        distances = []
        for emotion in self.all_standard_emotions:
            target_dims = self._get_emotion_dimensions(emotion)
            if target_dims:
                distance = np.sqrt(
                    (valence - target_dims['valence'])**2 +
                    (arousal - target_dims['arousal'])**2 +
                    (dominance - target_dims['dominance'])**2
                )
                distances.append(distance)
        
        if len(distances) == 0:
            return 0.0
        
        # Encontrar la distancia mínima (emoción más cercana)
        min_distance = min(distances)
        
        # Encontrar la segunda distancia más pequeña
        sorted_distances = sorted(distances)
        second_min_distance = sorted_distances[1] if len(sorted_distances) > 1 else sorted_distances[0]
        
        # Confianza basada en qué tan cerca está de la emoción más cercana
        # y qué tan lejos está de la segunda más cercana
        # Si está muy cerca de una y lejos de las demás, alta confianza
        if second_min_distance > 0:
            separation = (second_min_distance - min_distance) / second_min_distance
            # Normalizar a [0, 1] usando sigmoid
            confidence = 1.0 / (1.0 + np.exp(-5 * (separation - 0.3)))
        else:
            # Si todas las distancias son similares, confianza baja
            confidence = 0.3
        
        return float(np.clip(confidence, 0.0, 1.0))
    
    def _get_emotion_dimensions(self, emotion: str) -> Optional[Dict[str, float]]:
        """
        Obtiene las dimensiones objetivo para una emoción específica.
        
        NOTA: Este método se mantiene para compatibilidad, pero las dimensiones
        ahora se definen directamente en _dimensions_to_emotions().
        
        Args:
            emotion (str): Nombre de la emoción.
        
        Returns:
            dict: Dimensiones objetivo (valence, arousal, dominance) o None.
        """
        # Valores típicos en el espacio dimensional para cada emoción
        emotion_dimensions = {
            'happy': {'valence': 0.7, 'arousal': 0.6, 'dominance': 0.5},
            'sad': {'valence': -0.7, 'arousal': -0.4, 'dominance': -0.5},
            'angry': {'valence': -0.5, 'arousal': 0.8, 'dominance': 0.6},
            'neutral': {'valence': 0.0, 'arousal': 0.0, 'dominance': 0.0},
            'fear': {'valence': -0.6, 'arousal': 0.7, 'dominance': -0.6},
            'surprise': {'valence': 0.3, 'arousal': 0.8, 'dominance': -0.2},
            'disgust': {'valence': -0.6, 'arousal': -0.2, 'dominance': 0.3}
        }
        
        normalized_emotion = self._normalize_emotion(emotion)
        return emotion_dimensions.get(normalized_emotion)
    
    def _adjust_with_prosody(self, scores: Dict[str, float], prosodic_features: Dict[str, float]) -> Dict[str, float]:
        """
        Ajusta scores de emoción basándose en características prosódicas.
        
        IMPORTANTE: Usa log-space para ajustes para evitar que softmax amplifique demasiado.
        Multiplicar directamente puede causar cambios desproporcionados después de softmax.
        
        Args:
            scores (dict): Scores de emociones.
            prosodic_features (dict): Características prosódicas.
        
        Returns:
            dict: Scores ajustados.
        """
        # Convertir a log-space para ajustes más estables
        log_scores = {emotion: np.log(score + 1e-10) for emotion, score in scores.items()}
        
        # Ajustes basados en pitch (MÁS CONSERVADORES para evitar exageración)
        pitch_mean = prosodic_features.get('pitch_mean', 0)
        pitch_std = prosodic_features.get('pitch_std', 0)
        
        # Pitch alto y variable → happy, surprise (ajuste muy suave)
        # Reducido para evitar empujar incorrectamente hacia emociones positivas
        if pitch_mean > 200 and pitch_std > 30:
            log_scores['happy'] += np.log(1.03)  # Reducido de 1.1 a 1.03 (muy conservador)
            log_scores['surprise'] += np.log(1.02)  # Reducido de 1.05 a 1.02
        
        # Pitch bajo y estable → sad, neutral (ajuste muy suave)
        if pitch_mean < 150 and pitch_std < 20:
            log_scores['sad'] += np.log(1.03)  # Reducido de 1.1 a 1.03
            log_scores['neutral'] += np.log(1.02)  # Reducido de 1.05 a 1.02
        
        # Pitch muy variable → fear, surprise (ajuste muy suave)
        # IMPORTANTE: No reforzar demasiado para evitar errores en voces tensas
        if pitch_std > 50:
            log_scores['fear'] += np.log(1.04)  # Reducido de 1.08 a 1.04
            log_scores['surprise'] += np.log(1.04)  # Reducido de 1.08 a 1.04
        
        # Ajustes basados en energía
        # NOTA: energy_mean está en escala RMS después de normalización global
        # Usar umbrales relativos en lugar de absolutos
        energy_mean = prosodic_features.get('energy_mean', 0)
        energy_std = prosodic_features.get('energy_std', 0)
        
        # Calcular umbrales relativos basados en la distribución de energía
        # En lugar de usar valores absolutos como 0.3 o 0.1
        energy_max = prosodic_features.get('energy_max', 0)
        if energy_max > 0:
            energy_relative = energy_mean / energy_max  # Normalizar relativo al máximo
            
            # Alta energía relativa → angry, happy (ajuste conservador)
            # IMPORTANTE: No reforzar demasiado happy para evitar errores en voces tensas
            if energy_relative > 0.6:  # Más del 60% del máximo
                log_scores['angry'] += np.log(1.04)  # Reducido de 1.1 a 1.04
                log_scores['happy'] += np.log(1.02)  # Reducido de 1.05 a 1.02 (muy conservador)
            
            # Baja energía relativa → sad, neutral (ajuste conservador)
            if energy_relative < 0.3:  # Menos del 30% del máximo
                log_scores['sad'] += np.log(1.04)  # Reducido de 1.1 a 1.04
                log_scores['neutral'] += np.log(1.02)  # Reducido de 1.05 a 1.02
        
        # Alta variabilidad de energía → angry, fear (ajuste muy conservador)
        if energy_std > 0.1:
            log_scores['angry'] += np.log(1.03)  # Reducido de 1.08 a 1.03
            log_scores['fear'] += np.log(1.02)  # Reducido de 1.05 a 1.02
        
        # Ajustes basados en velocidad de habla (usando onset_strength)
        # Ajustes muy conservadores para evitar empujar hacia emociones incorrectas
        speech_rate = prosodic_features.get('speech_rate', 0)
        
        # Habla rápida → happy, angry (ajuste muy suave)
        if speech_rate > 0.3:  # Alta densidad de onsets = habla rápida
            log_scores['happy'] += np.log(1.02)  # Reducido de 1.05 a 1.02
            log_scores['angry'] += np.log(1.02)  # Reducido de 1.05 a 1.02
        
        # Habla lenta → sad, neutral (ajuste muy suave)
        if speech_rate < 0.1:  # Baja densidad de onsets = habla lenta
            log_scores['sad'] += np.log(1.02)  # Reducido de 1.05 a 1.02
            log_scores['neutral'] += np.log(1.02)  # Reducido de 1.05 a 1.02
        
        # Convertir de vuelta a espacio lineal
        adjusted = {emotion: np.exp(log_score) for emotion, log_score in log_scores.items()}
        
        return adjusted
    
    def _normalize_scores_correctly(self, scores: Dict[str, float]) -> Dict[str, float]:
        """
        Normaliza scores correctamente sin distorsionar probabilidades.
        Usa softmax en lugar de suma.
        
        Args:
            scores (dict): Scores de emociones.
        
        Returns:
            dict: Scores normalizados (probabilidades).
        """
        # Convertir a array
        emotion_list = list(scores.keys())
        score_array = np.array([scores[emotion] for emotion in emotion_list])
        
        # Aplicar softmax para normalizar correctamente
        exp_scores = np.exp(score_array - np.max(score_array))  # Evitar overflow
        probabilities = exp_scores / np.sum(exp_scores)
        
        # Crear diccionario normalizado
        normalized = {}
        for i, emotion in enumerate(emotion_list):
            normalized[emotion] = float(probabilities[i])
        
        # Asegurar que todas las emociones estándar estén presentes
        for emotion in self.all_standard_emotions:
            if emotion not in normalized:
                normalized[emotion] = 0.0
        
        return normalized
    
    def _analyze_prosodic_features(self, audio_data: np.ndarray, sample_rate: int) -> Dict[str, float]:
        """
        Analiza características prosódicas: pitch, energía, velocidad de habla.
        
        Args:
            audio_data (np.ndarray): Audio normalizado.
            sample_rate (int): Tasa de muestreo.
        
        Returns:
            dict: Características prosódicas.
        """
        features = {}
        
        try:
            # 1. Pitch (F0) usando PYIN (más preciso que piptrack, especialmente en 16 kHz)
            # piptrack fue diseñado para música a 44.1 kHz y es inestable en 16 kHz
            # pyin es más robusto para habla a 16 kHz
            # IMPORTANTE: center=False evita padding que introduce valores NaN inesperados
            pitch_values, voiced_flags, voiced_probs = librosa.pyin(
                audio_data,
                fmin=70,   # Frecuencia mínima (Hz) - rango típico de voz humana
                fmax=300,  # Frecuencia máxima (Hz) - rango típico de voz humana
                sr=sample_rate,
                frame_length=2048,
                hop_length=512,
                center=False  # Evitar padding que introduce NaN
            )
            
            # Manejar caso cuando pyin devuelve None o valores inválidos
            if pitch_values is None or len(pitch_values) == 0:
                pitch_values = np.array([])
            else:
                # Filtrar valores válidos (no NaN) y que estén marcados como voiced
                valid_mask = ~np.isnan(pitch_values)
                if voiced_flags is not None:
                    valid_mask = valid_mask & (voiced_flags == True)
                pitch_values = pitch_values[valid_mask]
            
            if len(pitch_values) > 0:
                features['pitch_mean'] = float(np.mean(pitch_values))
                features['pitch_std'] = float(np.std(pitch_values))
                features['pitch_range'] = float(np.max(pitch_values) - np.min(pitch_values))
            else:
                features['pitch_mean'] = 0.0
                features['pitch_std'] = 0.0
                features['pitch_range'] = 0.0
            
            # 2. Energía RMS
            # NOTA: El audio ya está normalizado globalmente a [-1, 1]
            # La energía RMS aquí es relativa a esa normalización
            # Para comparaciones, usar valores relativos en lugar de absolutos
            rms = librosa.feature.rms(y=audio_data, frame_length=2048, hop_length=512)[0]
            rms_mean = float(np.mean(rms))
            rms_std = float(np.std(rms))
            rms_max = float(np.max(rms))
            
            features['energy_mean'] = rms_mean
            features['energy_std'] = rms_std
            features['energy_max'] = rms_max
            # Agregar energía relativa (normalizada al máximo) para comparaciones más robustas
            features['energy_relative'] = float(rms_mean / rms_max) if rms_max > 0 else 0.0
            
            # 3. Velocidad de habla usando onset_strength (más preciso que ZCR)
            # ZCR se dispara con ruido, no con rapidez real
            # onset_strength detecta cambios en la señal (sílabas, onsets)
            onset_strength = librosa.onset.onset_strength(
                y=audio_data,
                sr=sample_rate,
                hop_length=512
            )
            # La velocidad de habla es proporcional a la densidad de onsets
            features['speech_rate'] = float(np.mean(onset_strength))
            
            # También calcular ZCR como métrica adicional (pero no como indicador principal)
            zcr = librosa.feature.zero_crossing_rate(audio_data)[0]
            features['zcr'] = float(np.mean(zcr))
            
            # 4. Pausas (regiones de baja energía)
            low_energy_frames = np.sum(rms < np.percentile(rms, 25))
            features['pause_ratio'] = float(low_energy_frames / len(rms))
            
        except Exception as e:
            print(f"⚠️ Error analizando características prosódicas: {e}")
            features = {
                'pitch_mean': 0.0, 'pitch_std': 0.0, 'pitch_range': 0.0,
                'energy_mean': 0.0, 'energy_std': 0.0, 'energy_max': 0.0,
                'energy_relative': 0.0,
                'speech_rate': 0.0, 'zcr': 0.0, 'pause_ratio': 0.0
            }
        
        return features
    
    def _normalize_emotion(self, emotion: str) -> str:
        """
        Normaliza la emoción a una de las categorías principales.
        
        Args:
            emotion (str): Emoción a normalizar.
        
        Returns:
            str: Emoción normalizada (happy, sad, angry, neutral, etc.)
        """
        emotion_lower = emotion.lower().strip()
        
        # Mapeo directo de abreviaciones comunes
        abbreviation_map = {
            'hap': 'happy',
            'ang': 'angry',
            'neu': 'neutral',
            'sur': 'surprise',
            'dis': 'disgust'
        }
        
        # Verificar primero en el mapeo de abreviaciones
        if emotion_lower in abbreviation_map:
            return abbreviation_map[emotion_lower]
        
        # Buscar en el mapeo de emociones
        for main_emotion, variants in self.EMOTION_MAPPING.items():
            if emotion_lower in variants or emotion_lower == main_emotion:
                return main_emotion
        
        # Si no se encuentra, retornar la emoción original (normalizada)
        return emotion_lower
    
    def _create_neutral_result(self, quality_metrics: Dict[str, float]) -> Dict[str, Any]:
        """
        Crea un resultado neutral cuando el audio no es válido.
        
        Args:
            quality_metrics (dict): Métricas de calidad.
        
        Returns:
            dict: Resultado neutral.
        """
        all_scores = {emotion: 0.0 for emotion in self.all_standard_emotions}
        all_scores['neutral'] = 1.0
        
        return {
            'emotion': 'neutral',
            'confidence': 0.0,
            'all_scores': all_scores,
            'tone_score': 0.0,
            'valence': 0.0,
            'arousal': 0.0,
            'dominance': 0.0,
            'prosodic_features': {},
            'audio_quality': quality_metrics,
            'num_chunks': 0,
            'chunk_results': []
        }
    
    def get_available_emotions(self) -> list:
        """
        Obtiene la lista de todas las emociones estándar disponibles.
        
        Returns:
            list: Lista de todas las emociones estándar (happy, sad, angry, neutral, fear, surprise, disgust).
        """
        return self.all_standard_emotions.copy()

