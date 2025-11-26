package com.upeu.attendance.dto;

import java.time.LocalDateTime;
import java.util.Map;

/**
 * DTO para transferencia de datos de Turno de Conversación
 */
public class ConversationTurnDTO {

    private String id;
    private String conversationId;
    private Integer turnNumber;
    private String userText;
    private String userEmotion;
    private Double emotionConfidence;
    private Map<String, Double> allEmotionScores;
    private String combinedEmotion;
    // Análisis de texto
    private String textSentiment;
    private Double textSentimentScore;
    private String textEmotion;
    private Double textEmotionScore;
    private Double textPolarity;
    private Map<String, Double> allTextSentimentScores;
    private String botQuestion;
    private String ollamaModel;
    private LocalDateTime createdAt;

    // Constructores
    public ConversationTurnDTO() {}

    // Getters y Setters
    public String getId() {
        return id;
    }

    public void setId(String id) {
        this.id = id;
    }

    public String getConversationId() {
        return conversationId;
    }

    public void setConversationId(String conversationId) {
        this.conversationId = conversationId;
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

    public Map<String, Double> getAllEmotionScores() {
        return allEmotionScores;
    }

    public void setAllEmotionScores(Map<String, Double> allEmotionScores) {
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

    public Map<String, Double> getAllTextSentimentScores() {
        return allTextSentimentScores;
    }

    public void setAllTextSentimentScores(Map<String, Double> allTextSentimentScores) {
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
}
