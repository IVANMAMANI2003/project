-- Script SQL para crear las tablas de conversaciones
-- Ejecutar este script en PostgreSQL para crear las nuevas tablas

-- Tabla: conversations
CREATE TABLE IF NOT EXISTS conversations (
    id VARCHAR(36) PRIMARY KEY,
    student_id VARCHAR(36),
    total_turns INTEGER NOT NULL,
    summary TEXT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP,
    CONSTRAINT fk_conversation_student 
        FOREIGN KEY (student_id) 
        REFERENCES students(id) 
        ON DELETE SET NULL
);

-- Tabla: conversation_turns
CREATE TABLE IF NOT EXISTS conversation_turns (
    id VARCHAR(36) PRIMARY KEY,
    conversation_id VARCHAR(36) NOT NULL,
    turn_number INTEGER NOT NULL,
    user_text TEXT NOT NULL,
    user_emotion VARCHAR(50) NOT NULL,
    emotion_confidence DOUBLE PRECISION NOT NULL,
    all_emotion_scores TEXT, -- JSON con todas las emociones
    combined_emotion TEXT,
    bot_question TEXT NOT NULL,
    ollama_model VARCHAR(50),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_turn_conversation 
        FOREIGN KEY (conversation_id) 
        REFERENCES conversations(id) 
        ON DELETE CASCADE
);

-- Índices para mejorar el rendimiento
CREATE INDEX IF NOT EXISTS idx_conversations_student_id ON conversations(student_id);
CREATE INDEX IF NOT EXISTS idx_conversations_created_at ON conversations(created_at);
CREATE INDEX IF NOT EXISTS idx_conversations_is_active ON conversations(is_active);

CREATE INDEX IF NOT EXISTS idx_conversation_turns_conversation_id ON conversation_turns(conversation_id);
CREATE INDEX IF NOT EXISTS idx_conversation_turns_turn_number ON conversation_turns(conversation_id, turn_number);
CREATE INDEX IF NOT EXISTS idx_conversation_turns_user_emotion ON conversation_turns(user_emotion);
CREATE INDEX IF NOT EXISTS idx_conversation_turns_created_at ON conversation_turns(created_at);

-- Comentarios en las tablas
COMMENT ON TABLE conversations IS 'Almacena conversaciones completas con el bot dinámico';
COMMENT ON TABLE conversation_turns IS 'Almacena cada turno individual de una conversación (usuario + bot)';

COMMENT ON COLUMN conversations.id IS 'ID único de la conversación (UUID)';
COMMENT ON COLUMN conversations.student_id IS 'ID del estudiante (opcional, puede ser conversación anónima)';
COMMENT ON COLUMN conversations.total_turns IS 'Número total de turnos en la conversación';
COMMENT ON COLUMN conversations.summary IS 'Resumen de la conversación';
COMMENT ON COLUMN conversations.is_active IS 'Indica si la conversación está activa';

COMMENT ON COLUMN conversation_turns.id IS 'ID único del turno (UUID)';
COMMENT ON COLUMN conversation_turns.conversation_id IS 'ID de la conversación a la que pertenece';
COMMENT ON COLUMN conversation_turns.turn_number IS 'Número de turno en la conversación';
COMMENT ON COLUMN conversation_turns.user_text IS 'Texto transcrito del usuario';
COMMENT ON COLUMN conversation_turns.user_emotion IS 'Emoción detectada (happy, sad, angry, neutral, etc.)';
COMMENT ON COLUMN conversation_turns.emotion_confidence IS 'Score de confianza de la emoción (0.0 - 1.0)';
COMMENT ON COLUMN conversation_turns.all_emotion_scores IS 'JSON con todas las emociones y sus scores';
COMMENT ON COLUMN conversation_turns.combined_emotion IS 'Análisis combinado de texto y tono';
COMMENT ON COLUMN conversation_turns.bot_question IS 'Pregunta generada por el bot';
COMMENT ON COLUMN conversation_turns.ollama_model IS 'Modelo de Ollama usado (ej: deepseek-r1:8b)';
