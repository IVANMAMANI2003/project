package com.upeu.attendance.controller;

import com.upeu.attendance.dto.CNNEmotionAnalysisRequest;
import com.upeu.attendance.dto.CNNEmotionAnalysisResponse;
import com.upeu.attendance.dto.CNNEmotionPredictionDto;
import com.upeu.attendance.service.CNNEmotionService;

import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import jakarta.validation.Valid;
import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Controlador para análisis de emociones usando CNN-VGG16
 */
@RestController
@RequestMapping("/cnn-emotions")
@RequiredArgsConstructor
@Slf4j
@CrossOrigin(origins = {"http://localhost:4200", "http://127.0.0.1:4200"})
@Tag(name = "CNN Emotion Analysis", description = "API para análisis de emociones usando CNN-VGG16")
public class CNNEmotionController {
    
    private final CNNEmotionService cnnEmotionService;
    
    /**
     * Analizar emoción en una imagen
     */
    @PostMapping("/analyze")
    public ResponseEntity<CNNEmotionAnalysisResponse> analyzeEmotion(
            @Valid @RequestBody CNNEmotionAnalysisRequest request) {
        
        log.info("🧠 Solicitud de análisis de emoción CNN-VGG16 recibida");
        
        try {
            CNNEmotionAnalysisResponse response = cnnEmotionService.analyzeEmotion(request);
            
            if (response.getSuccess()) {
                return ResponseEntity.ok(response);
            } else {
                return ResponseEntity.badRequest().body(response);
            }
            
        } catch (Exception e) {
            log.error("❌ Error en análisis de emoción: {}", e.getMessage(), e);
            
            CNNEmotionAnalysisResponse errorResponse = new CNNEmotionAnalysisResponse();
            errorResponse.setSuccess(false);
            errorResponse.setMessage("Error interno del servidor: " + e.getMessage());
            
            return ResponseEntity.internalServerError().body(errorResponse);
        }
    }
    
    /**
     * Obtener predicciones por estudiante
     */
    @GetMapping("/predictions/student/{studentId}")
    public ResponseEntity<List<CNNEmotionPredictionDto>> getPredictionsByStudent(
            @PathVariable String studentId) {
        
        log.info("📊 Obteniendo predicciones para estudiante: {}", studentId);
        
        try {
            List<CNNEmotionPredictionDto> predictions = cnnEmotionService.getPredictionsByStudent(studentId);
            return ResponseEntity.ok(predictions);
            
        } catch (Exception e) {
            log.error("❌ Error obteniendo predicciones por estudiante: {}", e.getMessage(), e);
            return ResponseEntity.internalServerError().build();
        }
    }
    
    /**
     * Obtener predicciones por sesión de clase
     */
    @GetMapping("/predictions/session/{classSessionId}")
    public ResponseEntity<List<CNNEmotionPredictionDto>> getPredictionsByClassSession(
            @PathVariable String classSessionId) {
        
        log.info("📊 Obteniendo predicciones para sesión: {}", classSessionId);
        
        try {
            List<CNNEmotionPredictionDto> predictions = cnnEmotionService.getPredictionsByClassSession(classSessionId);
            return ResponseEntity.ok(predictions);
            
        } catch (Exception e) {
            log.error("❌ Error obteniendo predicciones por sesión: {}", e.getMessage(), e);
            return ResponseEntity.internalServerError().build();
        }
    }
    
    /**
     * Obtener predicciones en un rango de fechas
     */
    @GetMapping("/predictions/date-range")
    public ResponseEntity<List<CNNEmotionPredictionDto>> getPredictionsByDateRange(
            @RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) LocalDateTime startDate,
            @RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) LocalDateTime endDate) {
        
        log.info("📊 Obteniendo predicciones entre {} y {}", startDate, endDate);
        
        try {
            List<CNNEmotionPredictionDto> predictions = cnnEmotionService.getPredictionsByDateRange(startDate, endDate);
            return ResponseEntity.ok(predictions);
            
        } catch (Exception e) {
            log.error("❌ Error obteniendo predicciones por rango de fechas: {}", e.getMessage(), e);
            return ResponseEntity.internalServerError().build();
        }
    }
    
    /**
     * Obtener predicciones con paginación
     */
    @GetMapping("/predictions")
    public ResponseEntity<Page<CNNEmotionPredictionDto>> getPredictions(
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "20") int size) {
        
        log.info("📊 Obteniendo predicciones paginadas: página {}, tamaño {}", page, size);
        
        try {
            Pageable pageable = PageRequest.of(page, size);
            Page<CNNEmotionPredictionDto> predictions = cnnEmotionService.getPredictions(pageable);
            return ResponseEntity.ok(predictions);
            
        } catch (Exception e) {
            log.error("❌ Error obteniendo predicciones paginadas: {}", e.getMessage(), e);
            return ResponseEntity.internalServerError().build();
        }
    }
    
    /**
     * Obtener estadísticas de emociones
     */
    @GetMapping("/statistics")
    public ResponseEntity<Map<String, Object>> getEmotionStatistics(
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) LocalDateTime startDate,
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) LocalDateTime endDate) {
        
        log.info("📈 Obteniendo estadísticas de emociones");
        
        try {
            Map<String, Object> statistics = cnnEmotionService.getEmotionStatistics(startDate, endDate);
            return ResponseEntity.ok(statistics);
            
        } catch (Exception e) {
            log.error("❌ Error obteniendo estadísticas: {}", e.getMessage(), e);
            return ResponseEntity.internalServerError().build();
        }
    }
    
    /**
     * Análisis rápido (sin guardar en BD)
     */
    @PostMapping("/analyze/quick")
    public ResponseEntity<CNNEmotionAnalysisResponse> quickAnalyze(
            @RequestBody Map<String, Object> request) {
        
        log.info("⚡ Análisis rápido de emoción solicitado");
        
        try {
            CNNEmotionAnalysisRequest analysisRequest = new CNNEmotionAnalysisRequest();
            analysisRequest.setImageBase64((String) request.get("image_base64"));
            analysisRequest.setModelType((String) request.getOrDefault("model_type", "custom"));
            analysisRequest.setDetectFaces((Boolean) request.getOrDefault("detect_faces", true));
            analysisRequest.setSavePrediction(false); // No guardar en BD
            analysisRequest.setSaveImage(false);
            
            CNNEmotionAnalysisResponse response = cnnEmotionService.analyzeEmotion(analysisRequest);
            
            if (response.getSuccess()) {
                return ResponseEntity.ok(response);
            } else {
                return ResponseEntity.badRequest().body(response);
            }
            
        } catch (Exception e) {
            log.error("❌ Error en análisis rápido: {}", e.getMessage(), e);
            
            CNNEmotionAnalysisResponse errorResponse = new CNNEmotionAnalysisResponse();
            errorResponse.setSuccess(false);
            errorResponse.setMessage("Error en análisis rápido: " + e.getMessage());
            
            return ResponseEntity.internalServerError().body(errorResponse);
        }
    }
    
    /**
     * Health check del servicio
     */
    @GetMapping("/health")
    public ResponseEntity<Map<String, Object>> healthCheck() {
        try {
            // Verificar estado del servicio Python
            Map<String, Object> pythonHealth = cnnEmotionService.checkPythonServiceHealth();
            
            Map<String, Object> health = new HashMap<>();
            health.put("status", pythonHealth.get("status"));
            health.put("timestamp", LocalDateTime.now());
            health.put("service", "CNN Emotion Analysis");
            health.put("version", "1.0.0");
            health.put("python_service", pythonHealth);
            
            boolean isHealthy = "healthy".equals(pythonHealth.get("status"));
            
            if (isHealthy) {
                return ResponseEntity.ok(health);
            } else {
                return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE).body(health);
            }
        } catch (Exception e) {
            Map<String, Object> health = new HashMap<>();
            health.put("status", "unhealthy");
            health.put("timestamp", LocalDateTime.now());
            health.put("service", "CNN Emotion Analysis");
            health.put("version", "1.0.0");
            health.put("error", e.getMessage());
            
            return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE).body(health);
        }
    }
    
    /**
     * Obtener información del modelo
     */
    @GetMapping("/model-info")
    public ResponseEntity<Map<String, Object>> getModelInfo() {
        Map<String, Object> modelInfo = Map.of(
            "supported_models", List.of("custom", "vgg16"),
            "supported_emotions", List.of("angry", "disgust", "fear", "happy", "neutral", "sad", "surprise"),
            "input_format", "base64 image",
            "output_format", "emotion probabilities",
            "features", List.of(
                "Face detection",
                "Multiple face support", 
                "Confidence scoring",
                "Bounding box detection",
                "Real-time analysis"
            )
        );
        
        return ResponseEntity.ok(modelInfo);
    }
}
