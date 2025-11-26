-- Script SQL para agregar columnas de análisis de texto a conversation_turns
-- Ejecutar este script en PostgreSQL para agregar las nuevas columnas

-- Agregar columnas de análisis de texto
ALTER TABLE conversation_turns 
ADD COLUMN IF NOT EXISTS text_sentiment VARCHAR(20), -- positive, negative, neutral
ADD COLUMN IF NOT EXISTS text_sentiment_score DOUBLE PRECISION,
ADD COLUMN IF NOT EXISTS text_emotion VARCHAR(50), -- Emoción detectada en el texto
ADD COLUMN IF NOT EXISTS text_emotion_score DOUBLE PRECISION,
ADD COLUMN IF NOT EXISTS text_polarity DOUBLE PRECISION, -- Polaridad del texto (-1.0 a 1.0)
ADD COLUMN IF NOT EXISTS all_text_sentiment_scores TEXT; -- JSON con todos los sentimientos

-- Agregar índices para mejorar consultas
CREATE INDEX IF NOT EXISTS idx_conversation_turns_text_sentiment ON conversation_turns(text_sentiment);
CREATE INDEX IF NOT EXISTS idx_conversation_turns_text_emotion ON conversation_turns(text_emotion);

-- Comentarios
COMMENT ON COLUMN conversation_turns.text_sentiment IS 'Sentimiento del texto (positive, negative, neutral)';
COMMENT ON COLUMN conversation_turns.text_sentiment_score IS 'Score de confianza del sentimiento (0.0 - 1.0)';
COMMENT ON COLUMN conversation_turns.text_emotion IS 'Emoción detectada en el contenido del texto';
COMMENT ON COLUMN conversation_turns.text_emotion_score IS 'Score de confianza de la emoción del texto (0.0 - 1.0)';
COMMENT ON COLUMN conversation_turns.text_polarity IS 'Polaridad del texto (-1.0 negativo a 1.0 positivo)';
COMMENT ON COLUMN conversation_turns.all_text_sentiment_scores IS 'JSON con todos los sentimientos y sus scores';

