package com.upeu.attendance.dto;

import java.time.LocalDateTime;
import java.util.Map;

/**
 * DTO para registros de emociones detectadas con CNN ResNet50
 */
public class CnnEmotionRecordDTO {

    private String id;
    private String studentId;
    private String studentName;
    private String emotionDetected;
    private Double confidenceScore;
    private Map<String, Double> allEmotions;
    private Map<String, Integer> faceBox; // {x, y, w, h}
    private String imagePath;
    private String imageBase64;
    private String modelVersion;
    private LocalDateTime detectionTime;
    private String notes;
    private LocalDateTime createdAt;

    // Constructores
    public CnnEmotionRecordDTO() {}

    public CnnEmotionRecordDTO(String emotionDetected, Double confidenceScore) {
        this.emotionDetected = emotionDetected;
        this.confidenceScore = confidenceScore;
        this.detectionTime = LocalDateTime.now();
        this.modelVersion = "resnet50";
    }

    // Getters y Setters
    public String getId() {
        return id;
    }

    public void setId(String id) {
        this.id = id;
    }

    public String getStudentId() {
        return studentId;
    }

    public void setStudentId(String studentId) {
        this.studentId = studentId;
    }

    public String getStudentName() {
        return studentName;
    }

    public void setStudentName(String studentName) {
        this.studentName = studentName;
    }

    public String getEmotionDetected() {
        return emotionDetected;
    }

    public void setEmotionDetected(String emotionDetected) {
        this.emotionDetected = emotionDetected;
    }

    public Double getConfidenceScore() {
        return confidenceScore;
    }

    public void setConfidenceScore(Double confidenceScore) {
        this.confidenceScore = confidenceScore;
    }

    public Map<String, Double> getAllEmotions() {
        return allEmotions;
    }

    public void setAllEmotions(Map<String, Double> allEmotions) {
        this.allEmotions = allEmotions;
    }

    public Map<String, Integer> getFaceBox() {
        return faceBox;
    }

    public void setFaceBox(Map<String, Integer> faceBox) {
        this.faceBox = faceBox;
    }

    public String getImagePath() {
        return imagePath;
    }

    public void setImagePath(String imagePath) {
        this.imagePath = imagePath;
    }

    public String getImageBase64() {
        return imageBase64;
    }

    public void setImageBase64(String imageBase64) {
        this.imageBase64 = imageBase64;
    }

    public String getModelVersion() {
        return modelVersion;
    }

    public void setModelVersion(String modelVersion) {
        this.modelVersion = modelVersion;
    }

    public LocalDateTime getDetectionTime() {
        return detectionTime;
    }

    public void setDetectionTime(LocalDateTime detectionTime) {
        this.detectionTime = detectionTime;
    }

    public String getNotes() {
        return notes;
    }

    public void setNotes(String notes) {
        this.notes = notes;
    }

    public LocalDateTime getCreatedAt() {
        return createdAt;
    }

    public void setCreatedAt(LocalDateTime createdAt) {
        this.createdAt = createdAt;
    }
}

