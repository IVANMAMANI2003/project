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
 * Entidad para registros de emociones detectadas usando modelo CNN ResNet50
 */
@Entity
@Table(name = "cnn_emotion_records")
public class CnnEmotionRecord {

    @Id
    @Column(length = 36)
    private String id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "student_id")
    private Student student;

    @Column(nullable = false, length = 50)
    private String emotionDetected;

    @Column(nullable = false)
    private Double confidenceScore;

    @Column(columnDefinition = "TEXT")
    private String allEmotions; // JSON con todas las emociones

    @Column(columnDefinition = "TEXT")
    private String faceBox; // JSON con ubicación de la cara (x, y, w, h)

    @Column(length = 500)
    private String imagePath;

    @Column(columnDefinition = "TEXT")
    private String imageBase64; // Imagen en base64 para preview

    @Column(length = 50)
    private String modelVersion; // Versión del modelo usado (ej: resnet50)

    @Column(nullable = false)
    private LocalDateTime detectionTime;

    @Column(columnDefinition = "TEXT")
    private String notes;

    @CreationTimestamp
    @Column(nullable = false, updatable = false)
    private LocalDateTime createdAt;

    // Constructores
    public CnnEmotionRecord() {}

    public CnnEmotionRecord(String emotionDetected, Double confidenceScore) {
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

    public Student getStudent() {
        return student;
    }

    public void setStudent(Student student) {
        this.student = student;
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

    public String getAllEmotions() {
        return allEmotions;
    }

    public void setAllEmotions(String allEmotions) {
        this.allEmotions = allEmotions;
    }

    public String getFaceBox() {
        return faceBox;
    }

    public void setFaceBox(String faceBox) {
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

    @Override
    public String toString() {
        return "CnnEmotionRecord{" +
                "id='" + id + '\'' +
                ", emotionDetected='" + emotionDetected + '\'' +
                ", confidenceScore=" + confidenceScore +
                ", modelVersion='" + modelVersion + '\'' +
                ", detectionTime=" + detectionTime +
                '}';
    }
}

