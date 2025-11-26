"""
Módulo de Análisis de Emoción por Voz (SER)
===========================================

Este módulo utiliza el modelo HuBERT de Superb para realizar
análisis de emoción por voz (Speech Emotion Recognition).

Modelo utilizado: "superb/hubert-base-superb-er"

Características:
- Análisis de emoción en tiempo real
- Procesamiento de audio a 16 kHz mono
- Normalización automática del audio
- Soporte para múltiples emociones
- Segmentación (chunking) para audios largos
- Filtrado de silencio y ruido
- Análisis de características prosódicas (pitch, energía, velocidad)
- Validación de calidad de audio (clipping, SNR)
"""

import warnings
from typing import Any, Dict, List, Optional, Tuple

import librosa
import numpy as np
import torch
from transformers import AutoFeatureExtractor, AutoModelForAudioClassification

# Suprimir advertencias de transformers
warnings.filterwarnings('ignore')


class VoiceEmotionAnalyzer:
    """
    Clase para realizar análisis de emoción por voz usando HuBERT.
    
    Atributos:
        model_name (str): Nombre del modelo a utilizar.
        feature_extractor: Extractor de características del modelo.
        model: Modelo de clasificación de emociones.
        device (str): Dispositivo a utilizar ('cuda' o 'cpu').
        emotion_labels (list): Lista de etiquetas de emociones.
    """
    
    # Mapeo de emociones del modelo (incluye abreviaciones comunes)
    EMOTION_MAPPING = {
        'happy': ['happy', 'hap', 'joy', 'excited', 'pleased', 'happiness'],
        'sad': ['sad', 'sorrow', 'unhappy', 'depressed', 'sadness'],
        'angry': ['angry', 'ang', 'anger', 'furious', 'irritated'],
        'neutral': ['neutral', 'neu', 'calm', 'normal'],
        'fear': ['fear', 'afraid', 'scared', 'fearful'],
        'surprise': ['surprise', 'surprised', 'shocked', 'sur'],
        'disgust': ['disgust', 'disgusted', 'dis']
    }
    
    def __init__(self, model_name: str = "superb/hubert-base-superb-er", 
                 device: Optional[str] = None,
                 chunk_duration: float = 2.0,
                 chunk_overlap: float = 0.5,
                 silence_threshold: float = 0.01,
                 min_audio_duration: float = 0.5):
        """
        Inicializa el analizador de emociones por voz.
        
        Args:
            model_name (str): Nombre del modelo a utilizar.
                             Por defecto "superb/hubert-base-superb-er".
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
        
        print(f"🔄 Cargando modelo de emoción '{model_name}' en {self.device}...")
        
        try:
            # Cargar extractor de características
            self.feature_extractor = AutoFeatureExtractor.from_pretrained(
                model_name,
                trust_remote_code=True
            )
            
            # Cargar modelo
            self.model = AutoModelForAudioClassification.from_pretrained(
                model_name,
                trust_remote_code=True
            )
            self.model.to(self.device)
            self.model.eval()
            
            # Obtener etiquetas de emociones del modelo
            if hasattr(self.model.config, 'id2label'):
                self.emotion_labels = list(self.model.config.id2label.values())
            else:
                # Etiquetas por defecto si no están disponibles
                self.emotion_labels = ['happy', 'sad', 'angry', 'neutral', 'fear', 'surprise', 'disgust']
            
            # Definir todas las emociones estándar que queremos mostrar
            self.all_standard_emotions = ['happy', 'sad', 'angry', 'neutral', 'fear', 'surprise', 'disgust']
            
            print(f"✅ Modelo de emoción cargado correctamente")
            print(f"   Emociones del modelo: {', '.join(self.emotion_labels)}")
            print(f"   Emociones estándar a mostrar: {', '.join(self.all_standard_emotions)}")
            print(f"   Chunk duration: {chunk_duration}s, Overlap: {chunk_overlap}s")
            
        except Exception as e:
            raise RuntimeError(f"Error al cargar modelo de emoción: {e}")
    
    def analyze(self, audio_data: np.ndarray, sample_rate: int = 16000) -> Dict[str, Any]:
        """
        Analiza la emoción en el audio con mejoras:
        - Segmentación (chunking) para audios largos
        - Filtrado de silencio y ruido
        - Análisis de características prosódicas
        - Validación de calidad de audio
        
        Args:
            audio_data (np.ndarray): Array de audio a analizar.
                                     Debe estar en formato float32, rango [-1, 1].
            sample_rate (int): Tasa de muestreo del audio. Por defecto 16000.
        
        Returns:
            dict: Diccionario con los resultados del análisis:
                - emotion: Emoción principal detectada
                - confidence: Nivel de confianza (0.0 - 1.0)
                - all_scores: Diccionario con todas las emociones y sus scores
                - tone_score: Score de la emoción principal
                - prosodic_features: Características prosódicas (pitch, energía, velocidad)
                - audio_quality: Métricas de calidad (SNR, clipping, etc.)
        """
        # Normalizar y validar audio
        audio_normalized = self._normalize_audio(audio_data, sample_rate)
        
        # Validar calidad de audio
        quality_metrics = self._validate_audio_quality(audio_normalized)
        
        # Filtrar silencio y ruido
        audio_filtered = self._remove_silence_and_noise(audio_normalized)
        
        # Verificar duración mínima después del filtrado
        duration = len(audio_filtered) / self.sample_rate
        if duration < self.min_audio_duration:
            print(f"⚠️ Audio demasiado corto después del filtrado ({duration:.2f}s < {self.min_audio_duration}s)")
            return self._create_neutral_result(quality_metrics)
        
        print(f"😊 Analizando emoción en audio ({len(audio_filtered)} muestras, {duration:.2f}s)...")
        
        try:
            # Analizar características prosódicas
            prosodic_features = self._analyze_prosodic_features(audio_filtered, self.sample_rate)
            
            # Segmentar audio si es necesario (chunking)
            chunks = self._segment_audio(audio_filtered)
            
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
            
            # Agregar resultados de chunks (promedio ponderado por confianza)
            aggregated_scores = self._aggregate_chunk_results(chunk_results)
            
            # Ajustar con características prosódicas
            final_scores = self._adjust_with_prosody(aggregated_scores, prosodic_features)
            
            # Normalizar scores correctamente (sin sumar probabilidades)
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
                'prosodic_features': prosodic_features,
                'audio_quality': quality_metrics,
                'num_chunks': len(chunks),
                'chunk_results': chunk_results
            }
            
            print(f"✅ Emoción detectada: {emotion} (confianza: {confidence:.2%}, {len(chunks)} chunks)")
            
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
            # Normalizar sin exceder el rango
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
        
        # Calcular SNR aproximado (energía de señal vs energía de ruido)
        # Asumimos que el ruido está en las frecuencias bajas y altas
        signal_energy = rms_energy
        noise_energy = np.std(audio_data[np.abs(audio_data) < 0.01]) if len(audio_data[np.abs(audio_data) < 0.01]) > 0 else 0.001
        snr_db = 20 * np.log10(signal_energy / noise_energy) if noise_energy > 0 else 60.0
        
        # Detectar saturación (valores muy altos)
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
    
    def _remove_silence_and_noise(self, audio_data: np.ndarray) -> np.ndarray:
        """
        Elimina silencio y ruido de fondo del audio.
        
        Args:
            audio_data (np.ndarray): Audio normalizado.
        
        Returns:
            np.ndarray: Audio con silencio y ruido eliminados.
        """
        # Calcular energía en ventanas pequeñas
        frame_length = int(0.025 * self.sample_rate)  # 25ms
        hop_length = int(0.010 * self.sample_rate)  # 10ms
        
        # Calcular energía por frame
        frames = librosa.util.frame(audio_data, frame_length=frame_length, hop_length=hop_length, axis=0)
        frame_energy = np.mean(frames ** 2, axis=0)
        
        # Umbral adaptativo (percentil 10 de la energía)
        energy_threshold = np.percentile(frame_energy, 10) * 2
        
        # Crear máscara de frames con energía suficiente
        energy_mask = frame_energy > max(energy_threshold, self.silence_threshold ** 2)
        
        # Aplicar máscara al audio
        if np.sum(energy_mask) == 0:
            # Si no hay frames válidos, retornar audio original
            return audio_data
        
        # Reconstruir audio sin silencio
        valid_frames = []
        for i, is_valid in enumerate(energy_mask):
            start = i * hop_length
            end = start + frame_length
            if is_valid and end <= len(audio_data):
                valid_frames.append(audio_data[start:end])
        
        if len(valid_frames) == 0:
            return audio_data
        
        # Concatenar frames válidos
        audio_clean = np.concatenate(valid_frames)
        
        return audio_clean
    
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
        Analiza un chunk individual de audio.
        
        Args:
            chunk (np.ndarray): Chunk de audio a analizar.
        
        Returns:
            dict: Resultados del análisis del chunk o None si falla.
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
                logits = outputs.logits
            
            # Obtener probabilidades (softmax)
            probabilities = torch.softmax(logits, dim=-1).cpu().numpy()[0]
            
            # Crear diccionario de scores normalizados
            scores = {}
            for i, emotion in enumerate(self.emotion_labels):
                normalized_emotion = self._normalize_emotion(emotion)
                score = float(probabilities[i])
                
                # Acumular scores por emoción normalizada (máximo, no suma)
                if normalized_emotion in scores:
                    scores[normalized_emotion] = max(scores[normalized_emotion], score)
                else:
                    scores[normalized_emotion] = score
            
            # Calcular confianza (entropía inversa)
            entropy = -np.sum(probabilities * np.log(probabilities + 1e-10))
            max_entropy = np.log(len(probabilities))
            confidence = 1.0 - (entropy / max_entropy)
            
            return {
                'scores': scores,
                'confidence': float(confidence),
                'probabilities': probabilities.tolist()
            }
            
        except Exception as e:
            print(f"⚠️ Error analizando chunk: {e}")
            return None
    
    def _aggregate_chunk_results(self, chunk_results: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Agrega resultados de múltiples chunks usando promedio ponderado por confianza.
        
        Args:
            chunk_results (list): Lista de resultados de chunks.
        
        Returns:
            dict: Scores agregados por emoción.
        """
        # Inicializar scores acumulados
        aggregated = {emotion: 0.0 for emotion in self.all_standard_emotions}
        total_weight = 0.0
        
        # Agregar scores ponderados por confianza
        for result in chunk_results:
            confidence = result.get('confidence', 0.5)
            scores = result.get('scores', {})
            weight = confidence
            
            for emotion, score in scores.items():
                if emotion in aggregated:
                    aggregated[emotion] += score * weight
            
            total_weight += weight
        
        # Normalizar por peso total
        if total_weight > 0:
            for emotion in aggregated:
                aggregated[emotion] /= total_weight
        
        return aggregated
    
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
            # 1. Pitch (F0) usando YIN
            pitches, magnitudes = librosa.piptrack(y=audio_data, sr=sample_rate, threshold=0.1)
            pitch_values = []
            for t in range(pitches.shape[1]):
                index = magnitudes[:, t].argmax()
                pitch = pitches[index, t]
                if pitch > 0:
                    pitch_values.append(pitch)
            
            if len(pitch_values) > 0:
                features['pitch_mean'] = float(np.mean(pitch_values))
                features['pitch_std'] = float(np.std(pitch_values))
                features['pitch_range'] = float(np.max(pitch_values) - np.min(pitch_values))
            else:
                features['pitch_mean'] = 0.0
                features['pitch_std'] = 0.0
                features['pitch_range'] = 0.0
            
            # 2. Energía RMS
            rms = librosa.feature.rms(y=audio_data, frame_length=2048, hop_length=512)[0]
            features['energy_mean'] = float(np.mean(rms))
            features['energy_std'] = float(np.std(rms))
            features['energy_max'] = float(np.max(rms))
            
            # 3. Velocidad de habla (zero crossing rate como proxy)
            zcr = librosa.feature.zero_crossing_rate(audio_data)[0]
            features['speech_rate'] = float(np.mean(zcr))
            
            # 4. Pausas (regiones de baja energía)
            low_energy_frames = np.sum(rms < np.percentile(rms, 25))
            features['pause_ratio'] = float(low_energy_frames / len(rms))
            
        except Exception as e:
            print(f"⚠️ Error analizando características prosódicas: {e}")
            features = {
                'pitch_mean': 0.0, 'pitch_std': 0.0, 'pitch_range': 0.0,
                'energy_mean': 0.0, 'energy_std': 0.0, 'energy_max': 0.0,
                'speech_rate': 0.0, 'pause_ratio': 0.0
            }
        
        return features
    
    def _adjust_with_prosody(self, scores: Dict[str, float], prosodic_features: Dict[str, float]) -> Dict[str, float]:
        """
        Ajusta scores de emoción basándose en características prosódicas.
        
        Args:
            scores (dict): Scores de emociones.
            prosodic_features (dict): Características prosódicas.
        
        Returns:
            dict: Scores ajustados.
        """
        adjusted = scores.copy()
        
        # Ajustes basados en pitch
        pitch_mean = prosodic_features.get('pitch_mean', 0)
        pitch_std = prosodic_features.get('pitch_std', 0)
        
        # Pitch alto y variable → happy, surprise
        if pitch_mean > 200 and pitch_std > 30:
            adjusted['happy'] *= 1.1
            adjusted['surprise'] *= 1.05
        
        # Pitch bajo y estable → sad, neutral
        if pitch_mean < 150 and pitch_std < 20:
            adjusted['sad'] *= 1.1
            adjusted['neutral'] *= 1.05
        
        # Pitch muy variable → fear, surprise
        if pitch_std > 50:
            adjusted['fear'] *= 1.1
            adjusted['surprise'] *= 1.1
        
        # Ajustes basados en energía
        energy_mean = prosodic_features.get('energy_mean', 0)
        energy_std = prosodic_features.get('energy_std', 0)
        
        # Alta energía → angry, happy
        if energy_mean > 0.3:
            adjusted['angry'] *= 1.1
            adjusted['happy'] *= 1.05
        
        # Baja energía → sad, neutral
        if energy_mean < 0.1:
            adjusted['sad'] *= 1.1
            adjusted['neutral'] *= 1.05
        
        # Alta variabilidad de energía → angry, fear
        if energy_std > 0.1:
            adjusted['angry'] *= 1.1
            adjusted['fear'] *= 1.05
        
        # Ajustes basados en velocidad de habla
        speech_rate = prosodic_features.get('speech_rate', 0)
        
        # Habla rápida → happy, angry
        if speech_rate > 0.1:
            adjusted['happy'] *= 1.05
            adjusted['angry'] *= 1.05
        
        # Habla lenta → sad, neutral
        if speech_rate < 0.05:
            adjusted['sad'] *= 1.05
            adjusted['neutral'] *= 1.05
        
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
            'prosodic_features': {},
            'audio_quality': quality_metrics,
            'num_chunks': 0,
            'chunk_results': []
        }
    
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
    
    def get_available_emotions(self) -> list:
        """
        Obtiene la lista de todas las emociones estándar disponibles.
        
        Returns:
            list: Lista de todas las emociones estándar (happy, sad, angry, neutral, fear, surprise, disgust).
        """
        return self.all_standard_emotions.copy()
