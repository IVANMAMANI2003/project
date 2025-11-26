"""
Módulo de Fusión de Resultados STT y SER
========================================

Este módulo combina los resultados de transcripción (STT) y análisis de emoción (SER)
para producir un análisis completo que incluye tanto el texto como el tono emocional.

Características:
- Fusión inteligente de texto y emoción
- Generación de análisis combinado
- Normalización de emociones
- Cálculo de scores de confianza
"""

from typing import Any, Dict, Optional

from .ser_emotion_advanced import AdvancedVoiceEmotionAnalyzer
from .stt_whisper import WhisperSTT
from .text_sentiment import TextSentimentAnalyzer


class VoiceAIFusion:
    """
    Clase para fusionar resultados de STT y SER.
    
    Atributos:
        stt_model: Modelo de transcripción (WhisperSTT).
        ser_model: Modelo de análisis de emoción (AdvancedVoiceEmotionAnalyzer).
    """
    
    def __init__(self, stt_model: Optional[WhisperSTT] = None, 
                 ser_model: Optional[AdvancedVoiceEmotionAnalyzer] = None,
                 text_sentiment_model: Optional[TextSentimentAnalyzer] = None):
        """
        Inicializa el fusionador de resultados.
        
        Args:
            stt_model (WhisperSTT, optional): Modelo de transcripción.
                                             Si es None, se crea uno nuevo.
            ser_model (AdvancedVoiceEmotionAnalyzer, optional): Modelo de emoción por voz.
                                                               Si es None, se crea uno nuevo.
            text_sentiment_model (TextSentimentAnalyzer, optional): Modelo de sentimiento de texto.
                                                                   Si es None, se crea uno nuevo.
        """
        # Inicializar modelos si no se proporcionan
        if stt_model is None:
            print("🔄 Inicializando modelo STT...")
            self.stt_model = WhisperSTT()
        else:
            self.stt_model = stt_model
        
        if ser_model is None:
            print("🔄 Inicializando modelo SER avanzado (emoción por voz con dimensiones)...")
            self.ser_model = AdvancedVoiceEmotionAnalyzer()
        else:
            self.ser_model = ser_model
        
        if text_sentiment_model is None:
            print("🔄 Inicializando modelo de sentimiento de texto...")
            self.text_sentiment_model = TextSentimentAnalyzer()
        else:
            self.text_sentiment_model = text_sentiment_model
        
        print("✅ Fusionador de resultados inicializado (STT + SER + Text Sentiment)")
    
    def process(self, audio_data, sample_rate: int = 16000, 
                language: Optional[str] = 'es') -> Dict[str, Any]:
        """
        Procesa audio completo: STT + SER y fusiona resultados.
        
        Args:
            audio_data: Array de audio a procesar (np.ndarray) o bytes WAV.
            sample_rate (int): Tasa de muestreo del audio. Por defecto 16000.
            language (str, optional): Idioma para STT. Por defecto 'es' (español).
                                     Si es None, se detecta automáticamente.
        
        Returns:
            dict: Diccionario con resultados fusionados:
                - transcription: Texto transcrito
                - voice_emotion_tone: Tono emocional detectado
                - tone_score: Score de confianza del tono (0.0 - 1.0)
                - all_tone_scores: Diccionario con todas las emociones y scores
                - combined_emotion: Análisis combinado de texto y tono
                - stt_result: Resultados completos de STT
                - ser_result: Resultados completos de SER
        """
        # Usar español por defecto si no se especifica idioma
        if language is None:
            language = 'es'
        
        print(f"🔄 Procesando audio completo (STT + SER + Text Sentiment) - Idioma: {language.upper()}...")
        
        # Procesar STT
        if isinstance(audio_data, bytes):
            stt_result = self.stt_model.transcribe_from_bytes(audio_data, language=language)
        else:
            stt_result = self.stt_model.transcribe(audio_data, sample_rate, language=language)
        
        # Procesar SER (emoción por voz)
        if isinstance(audio_data, bytes):
            ser_result = self.ser_model.analyze_from_bytes(audio_data)
        else:
            ser_result = self.ser_model.analyze(audio_data, sample_rate)
        
        # Procesar análisis de sentimiento del texto transcrito
        transcription = stt_result.get('text', '')
        text_sentiment_result = self.text_sentiment_model.analyze(transcription)
        
        # Fusionar resultados
        fused_result = self._fuse_results(stt_result, ser_result, text_sentiment_result)
        
        print("✅ Procesamiento completo finalizado")
        
        return fused_result
    
    def _fuse_results(self, stt_result: Dict[str, Any], 
                     ser_result: Dict[str, Any],
                     text_sentiment_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Fusiona los resultados de STT, SER y análisis de sentimiento de texto.
        
        Args:
            stt_result (dict): Resultados de transcripción.
            ser_result (dict): Resultados de análisis de emoción por voz.
            text_sentiment_result (dict): Resultados de análisis de sentimiento del texto.
        
        Returns:
            dict: Resultados fusionados.
        """
        transcription = stt_result.get('text', '')
        
        # Emociones del tono de voz (SER) - Modelo avanzado con dimensiones
        voice_emotion = ser_result.get('emotion', 'neutral')
        voice_tone_score = ser_result.get('tone_score', 0.0)
        all_voice_scores = ser_result.get('all_scores', {})
        
        # Dimensiones del modelo avanzado (valence, arousal, dominance)
        valence = ser_result.get('valence', 0.0)
        arousal = ser_result.get('arousal', 0.0)
        dominance = ser_result.get('dominance', 0.0)
        
        # Sentimiento y emoción del texto
        text_sentiment = text_sentiment_result.get('sentiment', 'neutral')
        text_sentiment_score = text_sentiment_result.get('sentiment_score', 0.0)
        text_emotion = text_sentiment_result.get('text_emotion', 'neutral')
        text_emotion_score = text_sentiment_result.get('emotion_score', 0.0)
        text_polarity = text_sentiment_result.get('polarity', 0.0)
        
        # Fusionar emociones: combinar emoción de voz y emoción del texto
        # Si ambas coinciden, aumentar confianza; si difieren, usar promedio ponderado
        if voice_emotion == text_emotion:
            # Coinciden: usar promedio con más peso a la que tenga mayor score
            final_emotion = voice_emotion
            final_score = (voice_tone_score * 0.6 + text_emotion_score * 0.4)
        else:
            # Difieren: usar la que tenga mayor score
            if voice_tone_score > text_emotion_score:
                final_emotion = voice_emotion
                final_score = voice_tone_score
            else:
                final_emotion = text_emotion
                final_score = text_emotion_score
        
        # Debug: imprimir todas las emociones detectadas
        print(f"🔍 Emoción por voz: {voice_emotion} (confianza: {voice_tone_score:.2%})")
        print(f"🔍 Emoción del texto: {text_emotion} (confianza: {text_emotion_score:.2%})")
        print(f"🔍 Sentimiento del texto: {text_sentiment} (confianza: {text_sentiment_score:.2%})")
        print(f"🔍 Emoción final fusionada: {final_emotion} (confianza: {final_score:.2%})")
        print(f"🔍 All voice scores recibidos: {all_voice_scores}")
        print(f"🔍 Tipo de all_voice_scores: {type(all_voice_scores)}, Longitud: {len(all_voice_scores) if isinstance(all_voice_scores, dict) else 'N/A'}")
        
        # Generar análisis combinado
        combined_emotion = self._generate_combined_emotion(
            transcription, 
            voice_emotion, voice_tone_score,
            text_emotion, text_emotion_score,
            text_sentiment, text_sentiment_score,
            final_emotion, final_score,
            all_voice_scores
        )
        
        return {
            'transcription': transcription,
            'voice_emotion_tone': final_emotion,  # Emoción final fusionada
            'tone_score': final_score,
            'all_tone_scores': all_voice_scores,
            'combined_emotion': combined_emotion,
            # Dimensiones del modelo avanzado
            'valence': valence,
            'arousal': arousal,
            'dominance': dominance,
            # Información adicional
            'voice_emotion': voice_emotion,  # Emoción solo del tono de voz
            'voice_tone_score': voice_tone_score,
            'text_emotion': text_emotion,  # Emoción solo del texto
            'text_emotion_score': text_emotion_score,
            'text_sentiment': text_sentiment,  # Sentimiento del texto (positive/negative/neutral)
            'text_sentiment_score': text_sentiment_score,
            'text_polarity': text_polarity,
            'stt_result': stt_result,
            'ser_result': ser_result,
            'text_sentiment_result': text_sentiment_result
        }
    
    def _generate_combined_emotion(self, text: str, 
                                    voice_emotion: str, voice_score: float,
                                    text_emotion: str, text_emotion_score: float,
                                    text_sentiment: str, text_sentiment_score: float,
                                    final_emotion: str, final_score: float,
                                    all_voice_scores: Optional[Dict[str, float]] = None) -> str:
        """
        Genera un análisis combinado de texto, tono de voz y sentimiento del texto.
        
        Args:
            text (str): Texto transcrito.
            voice_emotion (str): Emoción detectada en el tono de voz.
            voice_score (float): Score de confianza del tono de voz.
            text_emotion (str): Emoción detectada en el texto.
            text_emotion_score (float): Score de confianza de la emoción del texto.
            text_sentiment (str): Sentimiento del texto (positive/negative/neutral).
            text_sentiment_score (float): Score de confianza del sentimiento.
            final_emotion (str): Emoción final fusionada.
            final_score (float): Score de confianza final.
            all_voice_scores (dict, optional): Todas las emociones del tono de voz y sus scores.
        
        Returns:
            str: Análisis combinado.
        """
        # Mapeo de emociones a descripciones en español
        emotion_descriptions = {
            'happy': 'positivo y alegre',
            'sad': 'triste y melancólico',
            'angry': 'enojado y frustrado',
            'neutral': 'neutral y calmado',
            'fear': 'temeroso y ansioso',
            'surprise': 'sorprendido y asombrado',
            'disgust': 'disgustado y desagradado'
        }
        
        # Mapeo de sentimientos a descripciones
        sentiment_descriptions = {
            'positive': 'positivo',
            'negative': 'negativo',
            'neutral': 'neutro'
        }
        
        # Mapeo de emociones a nombres en español
        emotion_names_es = {
            'happy': 'alegre',
            'sad': 'triste',
            'angry': 'enojado',
            'neutral': 'neutral',
            'fear': 'temeroso',
            'surprise': 'sorprendido',
            'disgust': 'disgustado'
        }
        
        final_emotion_desc = emotion_descriptions.get(final_emotion, 'emocional')
        final_emotion_name = emotion_names_es.get(final_emotion, final_emotion)
        text_sentiment_desc = sentiment_descriptions.get(text_sentiment, 'neutro')
        
        # Determinar nivel de confianza
        if final_score >= 0.7:
            confidence_level = "alta"
        elif final_score >= 0.4:
            confidence_level = "moderada"
        else:
            confidence_level = "baja"
        
        # Construir análisis combinado
        parts = []
        
        if text:
            parts.append(f"El texto '{text}'")
        else:
            parts.append("El audio")
        
        # Agregar información sobre tono de voz
        if voice_emotion != 'neutral' or voice_score > 0.3:
            voice_desc = emotion_descriptions.get(voice_emotion, 'emocional')
            parts.append(f"fue expresado con un tono de voz {voice_desc} (confianza: {voice_score:.1%})")
        
        # Agregar información sobre sentimiento del texto
        if text_sentiment != 'neutral' or text_sentiment_score > 0.3:
            parts.append(f"y el contenido del texto muestra un sentimiento {text_sentiment_desc} (confianza: {text_sentiment_score:.1%})")
        
        # Si las emociones coinciden o difieren
        if voice_emotion == text_emotion and voice_emotion != 'neutral':
            parts.append(f"Ambos análisis coinciden en una emoción {final_emotion_name} (confianza {confidence_level}: {final_score:.1%})")
        elif voice_emotion != text_emotion and voice_emotion != 'neutral' and text_emotion != 'neutral':
            voice_name = emotion_names_es.get(voice_emotion, voice_emotion)
            text_name = emotion_names_es.get(text_emotion, text_emotion)
            parts.append(f"Se detectó una emoción {voice_name} en el tono de voz y {text_name} en el contenido del texto")
        
        # Si hay otras emociones significativas en el tono de voz
        secondary_emotions = []
        if all_voice_scores:
            sorted_emotions = sorted(
                [(e, s) for e, s in all_voice_scores.items() if e != final_emotion and s > 0.1],
                key=lambda x: x[1],
                reverse=True
            )
            for sec_emotion, sec_score in sorted_emotions[:2]:
                sec_name = emotion_names_es.get(sec_emotion, sec_emotion)
                secondary_emotions.append(f"{sec_name} ({sec_score:.0%})")
        
        if secondary_emotions:
            parts.append(f"También se detectaron matices de {', '.join(secondary_emotions)} en el tono de voz")
        
        combined = ". ".join(parts) + "."
        
        return combined
    
    def process_from_bytes(self, wav_bytes: bytes, 
                          language: Optional[str] = 'es') -> Dict[str, Any]:
        """
        Procesa audio desde bytes WAV.
        
        Args:
            wav_bytes (bytes): Datos WAV en formato bytes.
            language (str, optional): Idioma para STT. Por defecto 'es' (español).
        
        Returns:
            dict: Resultados fusionados.
        """
        return self.process(wav_bytes, language=language)
    
    def process_from_file(self, file_path: str, 
                         language: Optional[str] = 'es') -> Dict[str, Any]:
        """
        Procesa audio desde un archivo.
        
        Args:
            file_path (str): Ruta al archivo de audio.
            language (str, optional): Idioma para STT. Por defecto 'es' (español).
        
        Returns:
            dict: Resultados fusionados.
        """
        import soundfile as sf
        
        audio_data, sample_rate = sf.read(file_path)
        
        return self.process(audio_data, sample_rate, language)
