package com.upeu.attendance.dto;

import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

/**
 * DTO para solicitudes de análisis de emociones CNN-VGG16
 */
@Data
@NoArgsConstructor
@AllArgsConstructor
public class CNNEmotionAnalysisRequest {
    
    @NotBlank(message = "La imagen en base64 es requerida")
    @JsonProperty("image_base64")
    private String imageBase64;
    
    @JsonProperty("student_id")
    private String studentId; // Opcional
    
    @JsonProperty("class_session_id")
    private String classSessionId; // Opcional
    
    @JsonProperty("model_type")
    private String modelType = "custom"; // 'custom' o 'vgg16'
    
    @JsonProperty("detect_faces")
    private Boolean detectFaces = true;
    
    @JsonProperty("context_type")
    private String contextType = "analysis"; // 'attendance', 'monitoring', 'analysis'
    
    @JsonProperty("save_prediction")
    private Boolean savePrediction = true; // Si guardar en base de datos
    
    @JsonProperty("save_image")
    private Boolean saveImage = false; // Si guardar la imagen
    
    @JsonProperty("session_context")
    private String sessionContext; // JSON con contexto adicional
}
