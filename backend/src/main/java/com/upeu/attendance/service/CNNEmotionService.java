package com.upeu.attendance.service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.upeu.attendance.dto.CNNEmotionAnalysisRequest;
import com.upeu.attendance.dto.CNNEmotionAnalysisResponse;
import com.upeu.attendance.dto.CNNEmotionPredictionDto;
import com.upeu.attendance.entity.CNNEmotionPrediction;
import com.upeu.attendance.entity.Student;
import com.upeu.attendance.repository.CNNEmotionPredictionRepository;
import com.upeu.attendance.repository.StudentRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import java.time.LocalDateTime;
import java.util.*;
import java.util.stream.Collectors;

/**
 * Servicio para análisis de emociones usando CNN-VGG16
 */
@Service
@RequiredArgsConstructor
@Slf4j
public class CNNEmotionService {
    
    private final CNNEmotionPredictionRepository predictionRepository;
    private final StudentRepository studentRepository;
    private final RestTemplate restTemplate;
    private final ObjectMapper objectMapper;
    
    @Value("${python.service.url:http://localhost:5000}")
    private String pythonApiUrl;
    
    /**
     * Analiza emociones en una imagen usando CNN-VGG16
     */
    public CNNEmotionAnalysisResponse analyzeEmotion(CNNEmotionAnalysisRequest request) {
        try {
            log.info("🧠 Iniciando análisis de emoción CNN-VGG16");
            
            // Preparar request para Python API
            Map<String, Object> pythonRequest = new HashMap<>();
            pythonRequest.put("image_base64", request.getImageBase64());
            pythonRequest.put("model_type", request.getModelType());
            pythonRequest.put("detect_faces", request.getDetectFaces());
            
            // Headers
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);
            
            HttpEntity<Map<String, Object>> entity = new HttpEntity<>(pythonRequest, headers);
            
            // Llamar a Python API
            long startTime = System.currentTimeMillis();
            ResponseEntity<String> response;
            
            try {
                response = restTemplate.postForEntity(
                    pythonApiUrl + "/analyze_emotion_cnn", 
                    entity, 
                    String.class
                );
            } catch (Exception e) {
                log.warn("⚠️ Modelo CNN-VGG16 no disponible, usando modelo de emociones básico");
                // Fallback al endpoint de emociones básico
                response = restTemplate.postForEntity(
                    pythonApiUrl + "/emotions", 
                    entity, 
                    String.class
                );
            }
            
            long processingTime = System.currentTimeMillis() - startTime;
            
            if (response.getStatusCode().is2xxSuccessful()) {
                // Parsear respuesta
                JsonNode responseJson = objectMapper.readTree(response.getBody());
                
                // Verificar si es respuesta del modelo CNN o del modelo básico
                if (responseJson.has("success") && responseJson.get("success").asBoolean()) {
                    CNNEmotionAnalysisResponse analysisResponse = parseSuccessResponse(responseJson, processingTime);
                    
                    // Guardar predicción si se solicita
                    if (request.getSavePrediction()) {
                        String predictionId = savePrediction(request, analysisResponse, processingTime);
                        analysisResponse.setPredictionId(predictionId);
                    }
                    
                    log.info("✅ Análisis completado exitosamente en {}ms", processingTime);
                    return analysisResponse;
                } else if (responseJson.has("data")) {
                    // Respuesta del endpoint básico de emociones
                    CNNEmotionAnalysisResponse analysisResponse = parseBasicEmotionResponse(responseJson, processingTime);
                    
                    // Guardar predicción si se solicita
                    if (request.getSavePrediction()) {
                        String predictionId = savePrediction(request, analysisResponse, processingTime);
                        analysisResponse.setPredictionId(predictionId);
                    }
                    
                    log.info("✅ Análisis básico completado exitosamente en {}ms", processingTime);
                    return analysisResponse;
                } else {
                    String errorMsg = responseJson.has("error") ? responseJson.get("error").asText() : 
                                     responseJson.has("message") ? responseJson.get("message").asText() : "Error desconocido";
                    log.error("❌ Error en Python API: {}", errorMsg);
                    return createErrorResponse("Error en análisis: " + errorMsg);
                }
            } else {
                log.error("❌ Error HTTP en Python API: {}", response.getStatusCode());
                return createErrorResponse("Error de comunicación con Python API");
            }
            
        } catch (Exception e) {
            log.error("❌ Error en análisis de emoción: {}", e.getMessage(), e);
            return createErrorResponse("Error interno: " + e.getMessage());
        }
    }
    
    /**
     * Parsea respuesta exitosa de Python API
     */
    private CNNEmotionAnalysisResponse parseSuccessResponse(JsonNode responseJson, long processingTime) throws JsonProcessingException {
        CNNEmotionAnalysisResponse response = new CNNEmotionAnalysisResponse();
        response.setSuccess(true);
        response.setMessage("Análisis completado exitosamente");
        response.setProcessingTimeMs((double) processingTime);
        response.setFacesDetected(responseJson.get("faces_detected").asInt());
        
        // Parsear predicciones
        List<CNNEmotionAnalysisResponse.EmotionPredictionResult> predictions = new ArrayList<>();
        JsonNode predictionsNode = responseJson.get("predictions");
        
        if (predictionsNode.isArray()) {
            for (JsonNode predictionNode : predictionsNode) {
                CNNEmotionAnalysisResponse.EmotionPredictionResult prediction = new CNNEmotionAnalysisResponse.EmotionPredictionResult();
                prediction.setFaceId(predictionNode.get("face_id").asInt());
                prediction.setPredictedEmotion(predictionNode.get("predicted_emotion").asText());
                prediction.setConfidence(predictionNode.get("confidence").asDouble());
                prediction.setEmoji(predictionNode.get("emoji").asText());
                
                // Parsear bbox si existe
                if (predictionNode.has("bbox") && !predictionNode.get("bbox").isNull()) {
                    JsonNode bboxNode = predictionNode.get("bbox");
                    if (bboxNode.isArray() && bboxNode.size() == 4) {
                        CNNEmotionAnalysisResponse.BoundingBox bbox = new CNNEmotionAnalysisResponse.BoundingBox();
                        bbox.setX(bboxNode.get(0).asInt());
                        bbox.setY(bboxNode.get(1).asInt());
                        bbox.setWidth(bboxNode.get(2).asInt());
                        bbox.setHeight(bboxNode.get(3).asInt());
                        prediction.setBbox(bbox);
                    }
                }
                
                // Parsear probabilidades
                JsonNode probsNode = predictionNode.get("probabilities");
                Map<String, Double> probabilities = new HashMap<>();
                probsNode.fields().forEachRemaining(entry -> 
                    probabilities.put(entry.getKey(), entry.getValue().asDouble())
                );
                prediction.setProbabilities(probabilities);
                
                predictions.add(prediction);
            }
        }
        
        response.setPredictions(predictions);
        
        // Parsear información del modelo
        if (responseJson.has("model_info")) {
            JsonNode modelInfoNode = responseJson.get("model_info");
            CNNEmotionAnalysisResponse.ModelInfo modelInfo = new CNNEmotionAnalysisResponse.ModelInfo();
            modelInfo.setType(modelInfoNode.get("type").asText());
            modelInfo.setDevice(modelInfoNode.get("device").asText());
            
            // Parsear emociones
            List<String> emotions = new ArrayList<>();
            JsonNode emotionsNode = modelInfoNode.get("emotions");
            if (emotionsNode.isArray()) {
                emotionsNode.forEach(emotion -> emotions.add(emotion.asText()));
            }
            modelInfo.setEmotions(emotions);
            
            response.setModelInfo(modelInfo);
        }
        
        return response;
    }
    
    /**
     * Parsea respuesta del endpoint básico de emociones
     */
    private CNNEmotionAnalysisResponse parseBasicEmotionResponse(JsonNode responseJson, long processingTime) {
        CNNEmotionAnalysisResponse response = new CNNEmotionAnalysisResponse();
        response.setSuccess(true);
        response.setMessage("Análisis básico de emociones completado");
        response.setProcessingTimeMs((double) processingTime);
        response.setFacesDetected(1); // Asumimos 1 cara detectada
        
        // Crear predicción básica
        List<CNNEmotionAnalysisResponse.EmotionPredictionResult> predictions = new ArrayList<>();
        CNNEmotionAnalysisResponse.EmotionPredictionResult prediction = new CNNEmotionAnalysisResponse.EmotionPredictionResult();
        
        JsonNode dataNode = responseJson.get("data");
        prediction.setFaceId(0);
        prediction.setPredictedEmotion(dataNode.get("emotion").asText());
        prediction.setConfidence(dataNode.get("confidence").asDouble());
        prediction.setEmoji(getEmojiForEmotion(dataNode.get("emotion").asText()));
        
        // Crear probabilidades básicas
        Map<String, Double> probabilities = new HashMap<>();
        JsonNode allEmotionsNode = dataNode.get("all_emotions");
        if (allEmotionsNode != null && allEmotionsNode.isObject()) {
            allEmotionsNode.fields().forEachRemaining(entry -> 
                probabilities.put(entry.getKey(), entry.getValue().asDouble())
            );
        } else {
            // Crear probabilidades básicas si no están disponibles
            String dominantEmotion = dataNode.get("emotion").asText();
            double confidence = dataNode.get("confidence").asDouble();
            
            probabilities.put("angry", dominantEmotion.equals("angry") ? confidence : 0.1);
            probabilities.put("disgust", dominantEmotion.equals("disgust") ? confidence : 0.1);
            probabilities.put("fear", dominantEmotion.equals("fear") ? confidence : 0.1);
            probabilities.put("happy", dominantEmotion.equals("happy") ? confidence : 0.1);
            probabilities.put("neutral", dominantEmotion.equals("neutral") ? confidence : 0.1);
            probabilities.put("sad", dominantEmotion.equals("sad") ? confidence : 0.1);
            probabilities.put("surprise", dominantEmotion.equals("surprise") ? confidence : 0.1);
        }
        
        prediction.setProbabilities(probabilities);
        predictions.add(prediction);
        response.setPredictions(predictions);
        
        // Información básica del modelo
        CNNEmotionAnalysisResponse.ModelInfo modelInfo = new CNNEmotionAnalysisResponse.ModelInfo();
        modelInfo.setType("basic_emotion_model");
        modelInfo.setDevice("cpu");
        modelInfo.setEmotions(Arrays.asList("angry", "disgust", "fear", "happy", "neutral", "sad", "surprise"));
        response.setModelInfo(modelInfo);
        
        return response;
    }
    
    /**
     * Obtiene emoji para una emoción
     */
    private String getEmojiForEmotion(String emotion) {
        switch (emotion.toLowerCase()) {
            case "happy": return "😊";
            case "sad": return "😢";
            case "angry": return "😠";
            case "fear": return "😨";
            case "surprise": return "😮";
            case "disgust": return "🤢";
            case "neutral": return "😐";
            default: return "😐";
        }
    }
    
    /**
     * Guarda la predicción en base de datos
     */
    private String savePrediction(CNNEmotionAnalysisRequest request, CNNEmotionAnalysisResponse response, long processingTime) {
        try {
            if (response.getPredictions().isEmpty()) {
                return null;
            }
            
            // Usar la primera predicción (rostro principal)
            CNNEmotionAnalysisResponse.EmotionPredictionResult mainPrediction = response.getPredictions().get(0);
            
            CNNEmotionPrediction prediction = new CNNEmotionPrediction();
            prediction.setStudentId(request.getStudentId());
            prediction.setClassSessionId(request.getClassSessionId());
            
            // Información del modelo
            prediction.setModelType(request.getModelType());
            if (response.getModelInfo() != null) {
                prediction.setDeviceUsed(response.getModelInfo().getDevice());
            }
            
            // Detección de rostros
            prediction.setFacesDetected(response.getFacesDetected());
            if (mainPrediction.getBbox() != null) {
                prediction.setFaceBboxX(mainPrediction.getBbox().getX());
                prediction.setFaceBboxY(mainPrediction.getBbox().getY());
                prediction.setFaceBboxWidth(mainPrediction.getBbox().getWidth());
                prediction.setFaceBboxHeight(mainPrediction.getBbox().getHeight());
            }
            
            // Predicción principal
            prediction.setPredictedEmotion(mainPrediction.getPredictedEmotion());
            prediction.setConfidenceScore(mainPrediction.getConfidence());
            prediction.setEmotionEmoji(mainPrediction.getEmoji());
            
            // Probabilidades
            Map<String, Double> probs = mainPrediction.getProbabilities();
            prediction.setAllProbabilities(objectMapper.writeValueAsString(probs));
            prediction.setProbAngry(probs.get("angry"));
            prediction.setProbDisgust(probs.get("disgust"));
            prediction.setProbFear(probs.get("fear"));
            prediction.setProbHappy(probs.get("happy"));
            prediction.setProbNeutral(probs.get("neutral"));
            prediction.setProbSad(probs.get("sad"));
            prediction.setProbSurprise(probs.get("surprise"));
            
            // Metadatos
            prediction.setProcessingTimeMs((double) processingTime);
            prediction.setContextType(request.getContextType());
            prediction.setSessionContext(request.getSessionContext());
            
            // Guardar imagen si se solicita
            if (request.getSaveImage()) {
                prediction.setImageBase64(request.getImageBase64());
            }
            
            CNNEmotionPrediction saved = predictionRepository.save(prediction);
            log.info("💾 Predicción guardada con ID: {}", saved.getId());
            
            return saved.getId();
            
        } catch (Exception e) {
            log.error("❌ Error guardando predicción: {}", e.getMessage(), e);
            return null;
        }
    }
    
    /**
     * Crea respuesta de error
     */
    private CNNEmotionAnalysisResponse createErrorResponse(String message) {
        CNNEmotionAnalysisResponse response = new CNNEmotionAnalysisResponse();
        response.setSuccess(false);
        response.setMessage(message);
        response.setFacesDetected(0);
        response.setPredictions(new ArrayList<>());
        return response;
    }
    
    /**
     * Obtiene predicciones por estudiante
     */
    public List<CNNEmotionPredictionDto> getPredictionsByStudent(String studentId) {
        List<CNNEmotionPrediction> predictions = predictionRepository.findByStudentIdOrderByAnalysisTimestampDesc(studentId);
        return predictions.stream().map(this::convertToDto).collect(Collectors.toList());
    }
    
    /**
     * Obtiene predicciones por sesión de clase
     */
    public List<CNNEmotionPredictionDto> getPredictionsByClassSession(String classSessionId) {
        List<CNNEmotionPrediction> predictions = predictionRepository.findByClassSessionIdOrderByAnalysisTimestampDesc(classSessionId);
        return predictions.stream().map(this::convertToDto).collect(Collectors.toList());
    }
    
    /**
     * Obtiene predicciones en un rango de fechas
     */
    public List<CNNEmotionPredictionDto> getPredictionsByDateRange(LocalDateTime startDate, LocalDateTime endDate) {
        List<CNNEmotionPrediction> predictions = predictionRepository.findByAnalysisTimestampBetween(startDate, endDate);
        return predictions.stream().map(this::convertToDto).collect(Collectors.toList());
    }
    
    /**
     * Obtiene predicciones con paginación
     */
    public Page<CNNEmotionPredictionDto> getPredictions(Pageable pageable) {
        Page<CNNEmotionPrediction> predictions = predictionRepository.findAllByOrderByAnalysisTimestampDesc(pageable);
        return predictions.map(this::convertToDto);
    }
    
    /**
     * Obtiene estadísticas de emociones
     */
    public Map<String, Object> getEmotionStatistics(LocalDateTime startDate, LocalDateTime endDate) {
        List<Object[]> emotionCounts;
        
        if (startDate != null && endDate != null) {
            emotionCounts = predictionRepository.countByEmotionAndDateRange(startDate, endDate);
        } else {
            emotionCounts = predictionRepository.countByEmotion();
        }
        
        Map<String, Long> emotionMap = new HashMap<>();
        long total = 0;
        
        for (Object[] row : emotionCounts) {
            String emotion = (String) row[0];
            Long count = (Long) row[1];
            emotionMap.put(emotion, count);
            total += count;
        }
        
        // Calcular porcentajes
        Map<String, Double> percentages = new HashMap<>();
        for (Map.Entry<String, Long> entry : emotionMap.entrySet()) {
            double percentage = total > 0 ? (entry.getValue() * 100.0) / total : 0.0;
            percentages.put(entry.getKey(), percentage);
        }
        
        Map<String, Object> statistics = new HashMap<>();
        statistics.put("emotion_counts", emotionMap);
        statistics.put("emotion_percentages", percentages);
        statistics.put("total_predictions", total);
        
        return statistics;
    }
    
    /**
     * Convierte entidad a DTO
     */
    private CNNEmotionPredictionDto convertToDto(CNNEmotionPrediction entity) {
        CNNEmotionPredictionDto dto = new CNNEmotionPredictionDto();
        dto.setId(entity.getId());
        dto.setStudentId(entity.getStudentId());
        dto.setClassSessionId(entity.getClassSessionId());
        dto.setImagePath(entity.getImagePath());
        dto.setImageWidth(entity.getImageWidth());
        dto.setImageHeight(entity.getImageHeight());
        dto.setModelType(entity.getModelType());
        dto.setModelVersion(entity.getModelVersion());
        dto.setDeviceUsed(entity.getDeviceUsed());
        dto.setFacesDetected(entity.getFacesDetected());
        dto.setFaceBboxX(entity.getFaceBboxX());
        dto.setFaceBboxY(entity.getFaceBboxY());
        dto.setFaceBboxWidth(entity.getFaceBboxWidth());
        dto.setFaceBboxHeight(entity.getFaceBboxHeight());
        dto.setPredictedEmotion(entity.getPredictedEmotion());
        dto.setConfidenceScore(entity.getConfidenceScore());
        dto.setEmotionEmoji(entity.getEmotionEmoji());
        dto.setAllProbabilities(entity.getAllProbabilities());
        dto.setProbAngry(entity.getProbAngry());
        dto.setProbDisgust(entity.getProbDisgust());
        dto.setProbFear(entity.getProbFear());
        dto.setProbHappy(entity.getProbHappy());
        dto.setProbNeutral(entity.getProbNeutral());
        dto.setProbSad(entity.getProbSad());
        dto.setProbSurprise(entity.getProbSurprise());
        dto.setProcessingTimeMs(entity.getProcessingTimeMs());
        dto.setAnalysisTimestamp(entity.getAnalysisTimestamp());
        dto.setIsVerified(entity.getIsVerified());
        dto.setVerificationNotes(entity.getVerificationNotes());
        dto.setContextType(entity.getContextType());
        dto.setSessionContext(entity.getSessionContext());
        dto.setCreatedAt(entity.getCreatedAt());
        dto.setUpdatedAt(entity.getUpdatedAt());
        
        // Agregar información del estudiante si existe
        if (entity.getStudentId() != null) {
            Optional<Student> student = studentRepository.findById(entity.getStudentId());
            if (student.isPresent()) {
                dto.setStudentName(student.get().getFirstName() + " " + student.get().getLastName());
                dto.setStudentCode(student.get().getStudentCode());
            }
        }
        
        // Crear mapa de probabilidades
        if (entity.getAllProbabilities() != null) {
            try {
                Map<String, Double> probMap = objectMapper.readValue(entity.getAllProbabilities(), Map.class);
                dto.setProbabilitiesMap(probMap);
            } catch (JsonProcessingException e) {
                log.warn("Error parseando probabilidades JSON: {}", e.getMessage());
            }
        }
        
        return dto;
    }
    
    /**
     * Verifica el estado del servicio Python
     */
    public Map<String, Object> checkPythonServiceHealth() {
        try {
            ResponseEntity<String> response = restTemplate.getForEntity(
                pythonApiUrl + "/health", 
                String.class
            );
            
            if (response.getStatusCode().is2xxSuccessful()) {
                JsonNode responseJson = objectMapper.readTree(response.getBody());
                Map<String, Object> healthStatus = new HashMap<>();
                healthStatus.put("status", responseJson.get("status").asText());
                healthStatus.put("python_service_available", true);
                healthStatus.put("cnn_model_available", responseJson.path("models").path("cnn_emotion").asBoolean());
                return healthStatus;
            } else {
                return createHealthErrorResponse("Python service returned error: " + response.getStatusCode());
            }
            
        } catch (Exception e) {
            log.error("❌ Error verificando salud del servicio Python: {}", e.getMessage());
            return createHealthErrorResponse("Python service not available: " + e.getMessage());
        }
    }
    
    private Map<String, Object> createHealthErrorResponse(String message) {
        Map<String, Object> healthStatus = new HashMap<>();
        healthStatus.put("status", "unhealthy");
        healthStatus.put("python_service_available", false);
        healthStatus.put("cnn_model_available", false);
        healthStatus.put("error", message);
        return healthStatus;
    }
}
