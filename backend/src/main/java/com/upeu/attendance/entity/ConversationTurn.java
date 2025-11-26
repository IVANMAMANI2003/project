package com.upeu.attendance.entity;

import java.time.LocalDateTime;

import org.hibernate.annotations.CreationTimestamp;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;

/**
 * Entidad Turno de Conversación
 * Representa un turno individual en una conversación (usuario + bot)
 */
@Entity
@Table(name = "conversation_turns")
public class ConversationTurn {

    @Id
    @Column(length = 36)
    private String id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "conversation_id", nullable = false)
    private Conversation conversation;

    @Column(nullable = false)
    private Integer turnNumber;

    // Datos del usuario
    @Column(columnDefinition = "TEXT", nullable = false)
    private String userText; // Transcripción del usuario

    @Column(nullable = false)
    private String userEmotion; // Emoción detectada (happy, sad, angry, neutral, etc.)

    @Column(nullable = false)
    private Double emotionConfidence; // Score de confianza (0.0 - 1.0)

    @Column(columnDefinition = "TEXT")
    private String allEmotionScores; // JSON con todas las emociones y scores

    @Column(columnDefinition = "TEXT")
    private String combinedEmotion; // Análisis combinado

    // Análisis de texto (sentimiento y emoción del contenido)
    @Column(length = 20)
    private String textSentiment; // Sentimiento del texto (positive, negative, neutral)

    @Column
    private Double textSentimentScore; // Score de confianza del sentimiento (0.0 - 1.0)

    @Column(length = 50)
    private String textEmotion; // Emoción detectada en el texto

    @Column
    private Double textEmotionScore; // Score de confianza de la emoción del texto (0.0 - 1.0)

    @Column
    private Double textPolarity; // Polaridad del texto (-1.0 a 1.0)

    @Column(columnDefinition = "TEXT")
    private String allTextSentimentScores; // JSON con todos los sentimientos y scores

    // Datos del bot
    @Column(columnDefinition = "TEXT", nullable = false)
    private String botQuestion; // Pregunta generada por el bot

    @Column(length = 50)
    private String ollamaModel; // Modelo usado (ej: deepseek-r1:8b)

    @CreationTimestamp
    @Column(nullable = false, updatable = false)
    private LocalDateTime createdAt;

    // Constructores
    public ConversationTurn() {}

    public ConversationTurn(Conversation conversation, Integer turnNumber,
                           String userText, String userEmotion, Double emotionConfidence,
                           String botQuestion) {
        this.conversation = conversation;
        this.turnNumber = turnNumber;
        this.userText = userText;
        this.userEmotion = userEmotion;
        this.emotionConfidence = emotionConfidence;
        this.botQuestion = botQuestion;
    }

    // Getters y Setters
    public String getId() {
        return id;
    }

    public void setId(String id) {
        this.id = id;
    }

    public Conversation getConversation() {
        return conversation;
    }

    public void setConversation(Conversation conversation) {
        this.conversation = conversation;
    }

    public Integer getTurnNumber() {
        return turnNumber;
    }

    public void setTurnNumber(Integer turnNumber) {
        this.turnNumber = turnNumber;
    }

    public String getUserText() {
        return userText;
    }

    public void setUserText(String userText) {
        this.userText = userText;
    }

    public String getUserEmotion() {
        return userEmotion;
    }

    public void setUserEmotion(String userEmotion) {
        this.userEmotion = userEmotion;
    }

    public Double getEmotionConfidence() {
        return emotionConfidence;
    }

    public void setEmotionConfidence(Double emotionConfidence) {
        this.emotionConfidence = emotionConfidence;
    }

    public String getAllEmotionScores() {
        return allEmotionScores;
    }

    public void setAllEmotionScores(String allEmotionScores) {
        this.allEmotionScores = allEmotionScores;
    }

    public String getCombinedEmotion() {
        return combinedEmotion;
    }

    public void setCombinedEmotion(String combinedEmotion) {
        this.combinedEmotion = combinedEmotion;
    }

    public String getTextSentiment() {
        return textSentiment;
    }

    public void setTextSentiment(String textSentiment) {
        this.textSentiment = textSentiment;
    }

    public Double getTextSentimentScore() {
        return textSentimentScore;
    }

    public void setTextSentimentScore(Double textSentimentScore) {
        this.textSentimentScore = textSentimentScore;
    }

    public String getTextEmotion() {
        return textEmotion;
    }

    public void setTextEmotion(String textEmotion) {
        this.textEmotion = textEmotion;
    }

    public Double getTextEmotionScore() {
        return textEmotionScore;
    }

    public void setTextEmotionScore(Double textEmotionScore) {
        this.textEmotionScore = textEmotionScore;
    }

    public Double getTextPolarity() {
        return textPolarity;
    }

    public void setTextPolarity(Double textPolarity) {
        this.textPolarity = textPolarity;
    }

    public String getAllTextSentimentScores() {
        return allTextSentimentScores;
    }

    public void setAllTextSentimentScores(String allTextSentimentScores) {
        this.allTextSentimentScores = allTextSentimentScores;
    }

    public String getBotQuestion() {
        return botQuestion;
    }

    public void setBotQuestion(String botQuestion) {
        this.botQuestion = botQuestion;
    }

    public String getOllamaModel() {
        return ollamaModel;
    }

    public void setOllamaModel(String ollamaModel) {
        this.ollamaModel = ollamaModel;
    }

    public LocalDateTime getCreatedAt() {
        return createdAt;
    }

    public void setCreatedAt(LocalDateTime createdAt) {
        this.createdAt = createdAt;
    }

    @Override
    public String toString() {
        return "ConversationTurn{" +
                "id='" + id + '\'' +
                ", turnNumber=" + turnNumber +
                ", userEmotion='" + userEmotion + '\'' +
                ", emotionConfidence=" + emotionConfidence +
                '}';
    }
}
