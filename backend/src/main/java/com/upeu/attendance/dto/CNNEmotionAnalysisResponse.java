package com.upeu.attendance.dto;

import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.List;
import java.util.Map;

/**
 * DTO para respuestas de análisis de emociones CNN-VGG16
 */
@Data
@NoArgsConstructor
@AllArgsConstructor
public class CNNEmotionAnalysisResponse {
    
    private Boolean success;
    private String message;
    
    @JsonProperty("faces_detected")
    private Integer facesDetected;
    
    @JsonProperty("predictions")
    private List<EmotionPredictionResult> predictions;
    
    @JsonProperty("model_info")
    private ModelInfo modelInfo;
    
    @JsonProperty("processing_time_ms")
    private Double processingTimeMs;
    
    @JsonProperty("prediction_id")
    private String predictionId; // ID del registro guardado en BD
    
    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class EmotionPredictionResult {
        
        @JsonProperty("face_id")
        private Integer faceId;
        
        @JsonProperty("predicted_emotion")
        private String predictedEmotion;
        
        @JsonProperty("confidence")
        private Double confidence;
        
        @JsonProperty("emoji")
        private String emoji;
        
        @JsonProperty("bbox")
        private BoundingBox bbox;
        
        @JsonProperty("probabilities")
        private Map<String, Double> probabilities;
    }
    
    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class BoundingBox {
        private Integer x;
        private Integer y;
        private Integer width;
        private Integer height;
    }
    
    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class ModelInfo {
        private String type;
        private String device;
        private List<String> emotions;
        private String version;
    }
}
