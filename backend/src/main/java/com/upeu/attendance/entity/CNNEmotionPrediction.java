package com.upeu.attendance.entity;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.GenericGenerator;

import javax.persistence.*;
import java.time.LocalDateTime;

/**
 * Entidad para predicciones de emociones usando CNN-VGG16
 */
@Entity
@Table(name = "cnn_emotion_predictions")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class CNNEmotionPrediction {
    
    @Id
    @GeneratedValue(generator = "UUID")
    @GenericGenerator(name = "UUID", strategy = "org.hibernate.id.UUIDGenerator")
    @Column(name = "id", length = 36)
    private String id;
    
    @Column(name = "student_id", length = 36)
    private String studentId;
    
    @Column(name = "class_session_id", length = 36)
    private String classSessionId;
    
    // Información de la imagen
    @Column(name = "image_path", length = 500)
    private String imagePath;
    
    @Lob
    @Column(name = "image_base64")
    private String imageBase64;
    
    @Column(name = "image_width")
    private Integer imageWidth;
    
    @Column(name = "image_height")
    private Integer imageHeight;
    
    // Información del modelo
    @Column(name = "model_type", length = 50, nullable = false)
    private String modelType = "custom";
    
    @Column(name = "model_version", length = 50)
    private String modelVersion;
    
    @Column(name = "device_used", length = 20, nullable = false)
    private String deviceUsed = "cpu";
    
    // Detección de rostros
    @Column(name = "faces_detected", nullable = false)
    private Integer facesDetected = 1;
    
    @Column(name = "face_bbox_x")
    private Integer faceBboxX;
    
    @Column(name = "face_bbox_y")
    private Integer faceBboxY;
    
    @Column(name = "face_bbox_width")
    private Integer faceBboxWidth;
    
    @Column(name = "face_bbox_height")
    private Integer faceBboxHeight;
    
    // Predicción principal
    @Column(name = "predicted_emotion", length = 50, nullable = false)
    private String predictedEmotion;
    
    @Column(name = "confidence_score", nullable = false)
    private Double confidenceScore;
    
    @Column(name = "emotion_emoji", length = 10)
    private String emotionEmoji;
    
    // Probabilidades de todas las emociones (JSON)
    @Lob
    @Column(name = "all_probabilities")
    private String allProbabilities;
    
    // Probabilidades individuales
    @Column(name = "prob_angry")
    private Double probAngry;
    
    @Column(name = "prob_disgust")
    private Double probDisgust;
    
    @Column(name = "prob_fear")
    private Double probFear;
    
    @Column(name = "prob_happy")
    private Double probHappy;
    
    @Column(name = "prob_neutral")
    private Double probNeutral;
    
    @Column(name = "prob_sad")
    private Double probSad;
    
    @Column(name = "prob_surprise")
    private Double probSurprise;
    
    // Metadatos del análisis
    @Column(name = "processing_time_ms")
    private Double processingTimeMs;
    
    @Column(name = "analysis_timestamp", nullable = false)
    private LocalDateTime analysisTimestamp = LocalDateTime.now();
    
    @Column(name = "is_verified")
    private Boolean isVerified = false;
    
    @Lob
    @Column(name = "verification_notes")
    private String verificationNotes;
    
    // Contexto adicional
    @Column(name = "context_type", length = 50)
    private String contextType;
    
    @Lob
    @Column(name = "session_context")
    private String sessionContext;
    
    // Timestamps
    @Column(name = "created_at", nullable = false)
    private LocalDateTime createdAt = LocalDateTime.now();
    
    @Column(name = "updated_at")
    private LocalDateTime updatedAt = LocalDateTime.now();
    
    // Relaciones
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "student_id", insertable = false, updatable = false)
    private Student student;
    
    @PreUpdate
    public void preUpdate() {
        this.updatedAt = LocalDateTime.now();
    }
}
