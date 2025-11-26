"""
Módulo de Análisis de Sentimiento de Texto
==========================================

Este módulo analiza el sentimiento y emoción del texto transcrito
usando modelos de procesamiento de lenguaje natural (NLP).

Características:
- Análisis de sentimiento (positivo, negativo, neutro)
- Detección de emociones en el texto
- Soporte para español
- Análisis de polaridad y subjetividad
"""

import warnings
from typing import Any, Dict, Optional

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

# Suprimir advertencias
warnings.filterwarnings('ignore')


class TextSentimentAnalyzer:
    """
    Clase para realizar análisis de sentimiento y emoción en texto.
    
    Utiliza modelos pre-entrenados para español que pueden detectar:
    - Sentimiento (positivo, negativo, neutro)
    - Emociones en el texto
    """
    
    # Mapeo de emociones de texto a emociones estándar
    TEXT_EMOTION_MAPPING = {
        'joy': 'happy',
        'happiness': 'happy',
        'felicidad': 'happy',
        'alegría': 'happy',
        'sadness': 'sad',
        'tristeza': 'sad',
        'triste': 'sad',
        'anger': 'angry',
        'ira': 'angry',
        'enojo': 'angry',
        'enojado': 'angry',
        'fear': 'fear',
        'miedo': 'fear',
        'temor': 'fear',
        'surprise': 'surprise',
        'sorpresa': 'surprise',
        'disgust': 'disgust',
        'disgusto': 'disgust',
        'neutral': 'neutral',
        'neutro': 'neutral'
    }
    
    def __init__(self, model_name: Optional[str] = None, device: Optional[str] = None):
        """
        Inicializa el analizador de sentimiento de texto.
        
        Args:
            model_name (str, optional): Nombre del modelo a utilizar.
                                       Por defecto intenta cargar pysentimiento, luego modelo multilingüe.
            device (str, optional): Dispositivo a utilizar ('cuda' o 'cpu').
        """
        self.device = device if device else ("cuda" if torch.cuda.is_available() else "cpu")
        self.model = None
        self.tokenizer = None
        self.model_name = None
        
        # Lista de modelos a intentar en orden de preferencia
        preferred_models = [
            "pysentimiento/robertuito-sentiment-analysis",  # Específico para español (mejor)
            "nlptown/bert-base-multilingual-uncased-sentiment",  # Multilingüe (fallback)
        ]
        
        # Si se especifica un modelo, intentar solo ese
        if model_name:
            preferred_models = [model_name]
        
        # Intentar cargar cada modelo hasta que uno funcione
        for model_name_attempt in preferred_models:
            print(f"🔄 Intentando cargar modelo de sentimiento: {model_name_attempt}")
            try:
                # REALMENTE intentar cargar el modelo
                self.tokenizer = AutoTokenizer.from_pretrained(
                    model_name_attempt,
                    trust_remote_code=True
                )
                self.model = AutoModelForSequenceClassification.from_pretrained(
                    model_name_attempt,
                    trust_remote_code=True
                )
                self.model.to(self.device)
                self.model.eval()
                
                # Detectar número de clases del modelo
                num_labels = self.model.config.num_labels
                self.model_name = model_name_attempt
                print(f"✅ Modelo de sentimiento cargado correctamente: {model_name_attempt} ({num_labels} clases)")
                break  # Éxito, salir del loop
                
            except Exception as e:
                print(f"⚠️  Error cargando modelo {model_name_attempt}: {e}")
                # Limpiar intento fallido
                self.model = None
                self.tokenizer = None
                continue  # Intentar siguiente modelo
        
        # Si ningún modelo se pudo cargar, usar análisis básico mejorado
        if self.model is None or self.tokenizer is None:
            print(f"⚠️  No se pudo cargar ningún modelo de sentimiento, usando análisis básico mejorado")
            print(f"   Para mejor precisión, instala: pip install pysentimiento")
    
    def analyze(self, text: str) -> Dict[str, Any]:
        """
        Analiza el sentimiento y emoción del texto.
        
        Args:
            text (str): Texto a analizar.
        
        Returns:
            dict: Diccionario con resultados:
                - sentiment: Sentimiento detectado (positive, negative, neutral)
                - sentiment_score: Score de confianza del sentimiento (0.0 - 1.0)
                - text_emotion: Emoción detectada en el texto
                - emotion_score: Score de confianza de la emoción
                - polarity: Polaridad (-1.0 a 1.0, negativo a positivo)
                - all_sentiment_scores: Diccionario con todos los sentimientos
        """
        if not text or len(text.strip()) == 0:
            return {
                'sentiment': 'neutral',
                'sentiment_score': 0.0,
                'text_emotion': 'neutral',
                'emotion_score': 0.0,
                'polarity': 0.0,
                'all_sentiment_scores': {}
            }
        
        text = text.strip()
        print(f"📝 Analizando sentimiento del texto: '{text[:50]}{'...' if len(text) > 50 else ''}'")
        
        # Si no hay modelo, usar análisis básico mejorado basado en palabras clave
        if self.model is None or self.tokenizer is None:
            print(f"⚠️  Usando análisis básico mejorado (modelo no disponible)")
            return self._basic_sentiment_analysis(text)
        
        try:
            # Tokenizar texto
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True
            )
            
            # Mover a dispositivo
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Realizar inferencia
            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits
            
            # Obtener probabilidades
            probabilities = torch.softmax(logits, dim=-1).cpu().numpy()[0]
            
            # Interpretar resultados según el modelo
            if self.model_name and "pysentimiento" in self.model_name.lower():
                # Modelo pysentimiento: ['POS', 'NEG', 'NEU']
                # IMPORTANTE: Verificar el orden real de las clases del modelo
                # pysentimiento puede devolver en orden diferente
                if len(probabilities) >= 3:
                    # Asumir orden: [POS, NEG, NEU] o verificar con model.config.id2label
                    if hasattr(self.model.config, 'id2label'):
                        label_map = self.model.config.id2label
                        # Mapear según las etiquetas del modelo
                        sentiment_scores = {}
                        for idx, label in label_map.items():
                            label_lower = label.lower()
                            if 'pos' in label_lower or 'positive' in label_lower:
                                sentiment_scores['positive'] = float(probabilities[idx])
                            elif 'neg' in label_lower or 'negative' in label_lower:
                                sentiment_scores['negative'] = float(probabilities[idx])
                            elif 'neu' in label_lower or 'neutral' in label_lower:
                                sentiment_scores['neutral'] = float(probabilities[idx])
                        
                        # Si no se mapeó correctamente, usar orden por defecto
                        if len(sentiment_scores) < 3:
                            sentiment_scores = {
                                'positive': float(probabilities[0]),
                                'negative': float(probabilities[1]),
                                'neutral': float(probabilities[2]) if len(probabilities) > 2 else 0.0
                            }
                    else:
                        # Orden por defecto para pysentimiento: [POS, NEG, NEU]
                        sentiment_scores = {
                            'positive': float(probabilities[0]),
                            'negative': float(probabilities[1]),
                            'neutral': float(probabilities[2]) if len(probabilities) > 2 else 0.0
                        }
                else:
                    # Fallback si no hay suficientes clases
                    sentiment_scores = {
                        'positive': float(probabilities[0]) if len(probabilities) > 0 else 0.0,
                        'negative': float(probabilities[1]) if len(probabilities) > 1 else 0.0,
                        'neutral': 1.0 - sum([sentiment_scores.get('positive', 0), sentiment_scores.get('negative', 0)])
                    }
            elif "nlptown" in self.model_name.lower():
                # Modelo nlptown: 5 estrellas (1-5)
                # Convertir a positivo/negativo/neutro
                star_scores = {f'star_{i+1}': float(prob) for i, prob in enumerate(probabilities)}
                sentiment_scores = {
                    'positive': star_scores.get('star_4', 0.0) + star_scores.get('star_5', 0.0),
                    'negative': star_scores.get('star_1', 0.0) + star_scores.get('star_2', 0.0),
                    'neutral': star_scores.get('star_3', 0.0)
                }
            else:
                # Modelo genérico: asumir 3 clases
                labels = ['positive', 'negative', 'neutral']
                if len(probabilities) >= 3:
                    sentiment_scores = {
                        'positive': float(probabilities[0]),
                        'negative': float(probabilities[1]),
                        'neutral': float(probabilities[2])
                    }
                else:
                    sentiment_scores = {
                        'positive': float(probabilities[0]) if len(probabilities) > 0 else 0.0,
                        'negative': float(probabilities[1]) if len(probabilities) > 1 else 0.0,
                        'neutral': 1.0 - sum(sentiment_scores.values())
                    }
            
            # Encontrar sentimiento principal
            sentiment = max(sentiment_scores, key=sentiment_scores.get)
            sentiment_score = sentiment_scores[sentiment]
            
            # Calcular polaridad (-1.0 a 1.0)
            polarity = sentiment_scores.get('positive', 0.0) - sentiment_scores.get('negative', 0.0)
            
            # Detectar emoción en el texto (análisis básico basado en palabras clave)
            text_emotion, emotion_score = self._detect_text_emotion(text, sentiment_scores)
            
            result = {
                'sentiment': sentiment,
                'sentiment_score': sentiment_score,
                'text_emotion': text_emotion,
                'emotion_score': emotion_score,
                'polarity': polarity,
                'all_sentiment_scores': sentiment_scores
            }
            
            print(f"✅ Sentimiento detectado: {sentiment} (confianza: {sentiment_score:.2%}), Emoción: {text_emotion}")
            
            return result
            
        except Exception as e:
            print(f"⚠️  Error en análisis de sentimiento, usando análisis básico: {e}")
            return self._basic_sentiment_analysis(text)
    
    def _basic_sentiment_analysis(self, text: str) -> Dict[str, Any]:
        """
        Análisis básico de sentimiento usando palabras clave mejorado.
        
        MEJORADO: Detecta mejor sentimientos negativos y frases comunes.
        
        Args:
            text (str): Texto a analizar.
        
        Returns:
            dict: Resultados del análisis básico.
        """
        text_lower = text.lower()
        
        # Palabras clave para sentimiento positivo (expandido)
        positive_words = ['bien', 'bueno', 'excelente', 'genial', 'feliz', 'alegre', 
                         'contento', 'satisfecho', 'mejor', 'perfecto', 'maravilloso',
                         'increíble', 'fantástico', 'sí', 'claro', 'por supuesto',
                         'gracias', 'gracias', 'perfecto', 'estupendo', 'genial']
        
        # Palabras clave para sentimiento negativo (MEJORADO y expandido)
        negative_words = [
            # Palabras negativas directas
            'mal', 'malo', 'terrible', 'horrible', 'triste', 'deprimido',
            'enojado', 'frustrado', 'molesto', 'preocupado', 'asustado',
            'difícil', 'problema', 'error', 'fallo', 'fracaso',
            # Negaciones y expresiones negativas
            'no sé', 'no puedo', 'no entiendo', 'no funciona', 'no sirve',
            'nunca', 'nada', 'nadie', 'ningún', 'ninguna',
            # Expresiones de dificultad o negatividad
            'estoy mal', 'me siento mal', 'no sé qué hacer', 'no puedo más',
            'estoy triste', 'me siento triste', 'estoy preocupado', 'tengo miedo',
            'no me gusta', 'odio', 'detesto', 'cansado', 'agotado'
        ]
        
        # Contar palabras y frases (MEJORADO: detecta frases completas)
        pos_count = sum(1 for word in positive_words if word in text_lower)
        
        # Contar palabras negativas individuales
        neg_word_count = sum(1 for word in negative_words if len(word.split()) == 1 and word in text_lower)
        
        # Contar frases negativas (más de una palabra)
        neg_phrase_count = sum(1 for phrase in negative_words if len(phrase.split()) > 1 and phrase in text_lower)
        
        # Las frases tienen más peso que palabras individuales
        neg_count = neg_word_count + (neg_phrase_count * 2)
        
        # Determinar sentimiento con mejor lógica
        if neg_count > 0 and pos_count == 0:
            # Claramente negativo
            sentiment = 'negative'
            sentiment_score = min(0.7 + (neg_count * 0.1), 0.95)
        elif pos_count > 0 and neg_count == 0:
            # Claramente positivo
            sentiment = 'positive'
            sentiment_score = min(0.7 + (pos_count * 0.1), 0.95)
        elif neg_count > pos_count:
            # Más negativo que positivo
            sentiment = 'negative'
            sentiment_score = min(0.6 + ((neg_count - pos_count) * 0.1), 0.9)
        elif pos_count > neg_count:
            # Más positivo que negativo
            sentiment = 'positive'
            sentiment_score = min(0.6 + ((pos_count - neg_count) * 0.1), 0.9)
        else:
            # Empate o sin palabras clave claras
            sentiment = 'neutral'
            sentiment_score = 0.5
        
        # Crear diccionario de scores de sentimiento (normalizado)
        total_score = sentiment_score
        sentiment_scores = {
            'positive': sentiment_score if sentiment == 'positive' else (0.33 if sentiment == 'neutral' else 0.1),
            'negative': sentiment_score if sentiment == 'negative' else (0.33 if sentiment == 'neutral' else 0.1),
            'neutral': sentiment_score if sentiment == 'neutral' else 0.2
        }
        
        # Normalizar para que sumen aproximadamente 1.0
        total = sum(sentiment_scores.values())
        if total > 0:
            sentiment_scores = {k: v / total for k, v in sentiment_scores.items()}
            sentiment_score = sentiment_scores[sentiment]
        
        # Detectar emoción
        text_emotion, emotion_score = self._detect_text_emotion(text, sentiment_scores)
        
        # Calcular polaridad
        polarity = sentiment_scores.get('positive', 0.0) - sentiment_scores.get('negative', 0.0)
        
        return {
            'sentiment': sentiment,
            'sentiment_score': sentiment_score,
            'text_emotion': text_emotion,
            'emotion_score': emotion_score,
            'polarity': polarity,
            'all_sentiment_scores': sentiment_scores
        }
    
    def _detect_text_emotion(self, text: str, sentiment_scores: Dict[str, float]) -> tuple:
        """
        Detecta la emoción en el texto basándose en palabras clave y sentimiento.
        
        Args:
            text (str): Texto a analizar.
            sentiment_scores (dict): Scores de sentimiento.
        
        Returns:
            tuple: (emotion, score) - Emoción detectada y su score.
        """
        text_lower = text.lower()
        
        # Palabras clave por emoción
        emotion_keywords = {
            'happy': ['feliz', 'alegre', 'contento', 'satisfecho', 'bien', 'genial', 'excelente'],
            'sad': ['triste', 'deprimido', 'melancólico', 'desanimado', 'desesperado'],
            'angry': ['enojado', 'furioso', 'molesto', 'irritado', 'frustrado'],
            'fear': ['miedo', 'asustado', 'preocupado', 'ansioso', 'nervioso', 'temor'],
            'surprise': ['sorprendido', 'asombrado', 'sorpresa', 'increíble', 'impresionado'],
            'disgust': ['disgustado', 'repugnante', 'asqueado'],
            'neutral': []
        }
        
        # Contar coincidencias
        emotion_counts = {}
        for emotion, keywords in emotion_keywords.items():
            count = sum(1 for keyword in keywords if keyword in text_lower)
            if count > 0:
                emotion_counts[emotion] = count
        
        # Si hay emociones detectadas, usar la más frecuente
        if emotion_counts:
            emotion = max(emotion_counts, key=emotion_counts.get)
            # Score basado en frecuencia y sentimiento
            base_score = min(emotion_counts[emotion] * 0.2, 0.8)
            if emotion == 'happy' and sentiment_scores.get('positive', 0) > 0.5:
                emotion_score = base_score + 0.2
            elif emotion == 'sad' and sentiment_scores.get('negative', 0) > 0.5:
                emotion_score = base_score + 0.2
            else:
                emotion_score = base_score
        else:
            # Si no hay emociones específicas, inferir del sentimiento
            if sentiment_scores.get('positive', 0) > 0.6:
                emotion = 'happy'
                emotion_score = sentiment_scores['positive'] * 0.7
            elif sentiment_scores.get('negative', 0) > 0.6:
                emotion = 'sad'
                emotion_score = sentiment_scores['negative'] * 0.7
            else:
                emotion = 'neutral'
                emotion_score = 0.5
        
        return emotion, min(emotion_score, 1.0)

