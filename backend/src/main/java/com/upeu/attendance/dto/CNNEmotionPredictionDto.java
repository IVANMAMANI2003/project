package com.upeu.attendance.dto;

import com.fasterxml.jackson.annotation.JsonFormat;
import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;
import java.util.Map;

/**
 * DTO para predicciones de emociones CNN-VGG16
 */
@Data
@NoArgsConstructor
@AllArgsConstructor
public class CNNEmotionPredictionDto {
    
    private String id;
    
    @JsonProperty("student_id")
    private String studentId;
    
    @JsonProperty("class_session_id")
    private String classSessionId;
    
    // Información de la imagen
    @JsonProperty("image_path")
    private String imagePath;
    
    @JsonProperty("image_base64")
    private String imageBase64;
    
    @JsonProperty("image_width")
    private Integer imageWidth;
    
    @JsonProperty("image_height")
    private Integer imageHeight;
    
    // Información del modelo
    @JsonProperty("model_type")
    private String modelType;
    
    @JsonProperty("model_version")
    private String modelVersion;
    
    @JsonProperty("device_used")
    private String deviceUsed;
    
    // Detección de rostros
    @JsonProperty("faces_detected")
    private Integer facesDetected;
    
    @JsonProperty("face_bbox_x")
    private Integer faceBboxX;
    
    @JsonProperty("face_bbox_y")
    private Integer faceBboxY;
    
    @JsonProperty("face_bbox_width")
    private Integer faceBboxWidth;
    
    @JsonProperty("face_bbox_height")
    private Integer faceBboxHeight;
    
    // Predicción principal
    @JsonProperty("predicted_emotion")
    private String predictedEmotion;
    
    @JsonProperty("confidence_score")
    private Double confidenceScore;
    
    @JsonProperty("emotion_emoji")
    private String emotionEmoji;
    
    // Probabilidades
    @JsonProperty("all_probabilities")
    private String allProbabilities; // JSON string
    
    @JsonProperty("prob_angry")
    private Double probAngry;
    
    @JsonProperty("prob_disgust")
    private Double probDisgust;
    
    @JsonProperty("prob_fear")
    private Double probFear;
    
    @JsonProperty("prob_happy")
    private Double probHappy;
    
    @JsonProperty("prob_neutral")
    private Double probNeutral;
    
    @JsonProperty("prob_sad")
    private Double probSad;
    
    @JsonProperty("prob_surprise")
    private Double probSurprise;
    
    // Metadatos
    @JsonProperty("processing_time_ms")
    private Double processingTimeMs;
    
    @JsonProperty("analysis_timestamp")
    @JsonFormat(pattern = "yyyy-MM-dd'T'HH:mm:ss")
    private LocalDateTime analysisTimestamp;
    
    @JsonProperty("is_verified")
    private Boolean isVerified;
    
    @JsonProperty("verification_notes")
    private String verificationNotes;
    
    @JsonProperty("context_type")
    private String contextType;
    
    @JsonProperty("session_context")
    private String sessionContext; // JSON string
    
    @JsonProperty("created_at")
    @JsonFormat(pattern = "yyyy-MM-dd'T'HH:mm:ss")
    private LocalDateTime createdAt;
    
    @JsonProperty("updated_at")
    @JsonFormat(pattern = "yyyy-MM-dd'T'HH:mm:ss")
    private LocalDateTime updatedAt;
    
    // Información adicional del estudiante (para respuestas)
    @JsonProperty("student_name")
    private String studentName;
    
    @JsonProperty("student_code")
    private String studentCode;
    
    // Resumen de probabilidades como Map para facilitar el uso en frontend
    @JsonProperty("probabilities_map")
    private Map<String, Double> probabilitiesMap;
}
