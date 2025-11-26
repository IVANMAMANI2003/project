package com.upeu.attendance.controller;

import java.util.List;
import java.util.Map;
import java.util.Optional;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.upeu.attendance.dto.CnnEmotionRecordDTO;
import com.upeu.attendance.integration.PythonIntegrationService;
import com.upeu.attendance.service.CnnFaceService;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;

/**
 * Controlador REST para gestión de emociones detectadas con CNN ResNet50
 */
@RestController
@RequestMapping("/cnn-face")
@CrossOrigin(origins = {"http://localhost:4200", "http://127.0.0.1:4200"})
@Tag(name = "CNN Face Recognition", description = "API para detección de emociones usando modelo CNN ResNet50")
public class CnnFaceController {

    private static final Logger log = LoggerFactory.getLogger(CnnFaceController.class);

    @Autowired
    private CnnFaceService cnnFaceService;

    @Autowired
    private PythonIntegrationService pythonIntegrationService;

    /**
     * Detecta emociones faciales usando modelo CNN ResNet50
     */
    @Operation(summary = "Detectar emociones con CNN", 
               description = "Detecta emociones faciales usando modelo CNN ResNet50 y guarda el resultado")
    @PostMapping("/detect")
    public ResponseEntity<Map<String, Object>> detectCnnEmotions(
            @Parameter(description = "Datos de la imagen para detección de emociones") 
            @RequestBody Map<String, Object> request) {
        
        log.info("POST /cnn-face/detect - Detectando emociones con CNN ResNet50");
        log.debug("Request body keys: {}", request.keySet());
        
        try {
            // Verificar si el servicio Python está disponible
            log.debug("Verificando disponibilidad del servicio Python...");
            if (!pythonIntegrationService.isPythonServiceAvailable()) {
                log.warn("Servicio Python no disponible");
                return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE)
                    .body(Map.of("success", false, "message", "Servicio de reconocimiento no disponible"));
            }
            log.debug("Servicio Python disponible");

            String imageBase64 = (String) request.get("image_base64");
            String studentId = (String) request.get("student_id");
            String notes = (String) request.get("notes");

            log.debug("imageBase64 presente: {}, studentId: {}, notes: {}", 
                imageBase64 != null && !imageBase64.isEmpty(), studentId, notes);

            if (imageBase64 == null || imageBase64.isEmpty()) {
                log.warn("Imagen base64 no proporcionada");
                return ResponseEntity.badRequest()
                    .body(Map.of("success", false, "message", "Imagen base64 requerida"));
            }

            // Llamar al servicio Python
            log.debug("Llamando al servicio Python para detectar emociones con CNN...");
            Map<String, Object> pythonResponse = pythonIntegrationService.detectCnnEmotions(
                imageBase64, studentId, notes);
            
            log.debug("Respuesta del servicio Python: success={}, message={}", 
                pythonResponse.get("success"), pythonResponse.get("message"));

            if (!Boolean.TRUE.equals(pythonResponse.get("success"))) {
                log.warn("Error en detección de emociones CNN: {}", pythonResponse.get("message"));
                return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(pythonResponse);
            }

            // Extraer datos de la respuesta
            Map<String, Object> data = (Map<String, Object>) pythonResponse.get("data");
            if (data == null) {
                log.warn("Respuesta del servicio Python sin datos");
                return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(Map.of("success", false, "message", "Respuesta inválida del servicio"));
            }

            // Crear DTO para guardar en BD
            CnnEmotionRecordDTO dto = new CnnEmotionRecordDTO();
            dto.setEmotionDetected((String) data.get("emotion"));
            Object confidence = data.get("confidence");
            if (confidence instanceof Number) {
                dto.setConfidenceScore(((Number) confidence).doubleValue());
            }
            
            // Convertir all_emotions
            Object allEmotionsObj = data.get("all_emotions");
            if (allEmotionsObj instanceof Map) {
                @SuppressWarnings("unchecked")
                Map<String, Double> allEmotions = (Map<String, Double>) allEmotionsObj;
                dto.setAllEmotions(allEmotions);
            }
            
            // Convertir face_box
            Object faceBoxObj = data.get("face_box");
            if (faceBoxObj instanceof Map) {
                @SuppressWarnings("unchecked")
                Map<String, Integer> faceBox = (Map<String, Integer>) faceBoxObj;
                dto.setFaceBox(faceBox);
            }
            
            dto.setImagePath((String) data.get("image_path"));
            dto.setImageBase64(imageBase64);
            dto.setStudentId(studentId);
            dto.setNotes(notes);

            // Guardar en la base de datos
            CnnEmotionRecordDTO saved = cnnFaceService.createCnnEmotionRecord(dto);

            // Actualizar respuesta con el ID del registro guardado
            data.put("id", saved.getId());
            pythonResponse.put("data", data);

            log.info("POST /cnn-face/detect - Emoción CNN detectada y guardada: {}", saved.getId());
            return ResponseEntity.ok(pythonResponse);

        } catch (Exception e) {
            log.error("Error detectando emociones CNN: {}", e.getMessage(), e);
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                .body(Map.of("success", false, "message", "Error interno: " + e.getMessage()));
        }
    }

    /**
     * Obtiene todas las emociones CNN detectadas
     */
    @Operation(summary = "Obtener historial de emociones CNN", 
               description = "Retorna el historial de todas las emociones detectadas con CNN ResNet50")
    @GetMapping
    public ResponseEntity<List<CnnEmotionRecordDTO>> getAllCnnEmotions(
            @Parameter(description = "ID del estudiante para filtrar") 
            @RequestParam(required = false) String studentId,
            @Parameter(description = "Límite de resultados") 
            @RequestParam(defaultValue = "100") int limit,
            @RequestParam(defaultValue = "0") int offset) {
        
        log.info("GET /cnn-face - Obteniendo emociones CNN (studentId: {}, limit: {}, offset: {})", 
            studentId, limit, offset);
        
        try {
            List<CnnEmotionRecordDTO> emotions;
            
            if (studentId != null && !studentId.isEmpty()) {
                emotions = cnnFaceService.getCnnEmotionsByStudent(studentId);
            } else {
                emotions = cnnFaceService.getCnnEmotions(limit, offset);
            }
            
            log.info("GET /cnn-face - Encontradas {} emociones CNN", emotions.size());
            return ResponseEntity.ok(emotions);
            
        } catch (Exception e) {
            log.error("Error obteniendo emociones CNN: {}", e.getMessage(), e);
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).build();
        }
    }

    /**
     * Obtiene una emoción CNN por ID
     */
    @Operation(summary = "Obtener emoción CNN por ID", 
               description = "Retorna los detalles de una emoción CNN específica")
    @GetMapping("/{id}")
    public ResponseEntity<CnnEmotionRecordDTO> getCnnEmotionById(
            @Parameter(description = "ID de la emoción CNN") 
            @PathVariable String id) {
        
        log.info("GET /cnn-face/{} - Obteniendo emoción CNN", id);
        
        try {
            Optional<CnnEmotionRecordDTO> emotion = cnnFaceService.getCnnEmotionById(id);
            
            if (emotion.isPresent()) {
                return ResponseEntity.ok(emotion.get());
            } else {
                return ResponseEntity.notFound().build();
            }
            
        } catch (Exception e) {
            log.error("Error obteniendo emoción CNN: {}", e.getMessage(), e);
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).build();
        }
    }
}

