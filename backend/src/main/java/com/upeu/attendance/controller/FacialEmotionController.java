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

import com.upeu.attendance.dto.FacialEmotionRecordDTO;
import com.upeu.attendance.integration.PythonIntegrationService;
import com.upeu.attendance.service.FacialEmotionService;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;

/**
 * Controlador REST para gestión de emociones faciales
 */
@RestController
@RequestMapping("/facial-emotions")
@CrossOrigin(origins = {"http://localhost:4200", "http://127.0.0.1:4200"})
@Tag(name = "Emociones Faciales", description = "API para detección y gestión de emociones faciales")
public class FacialEmotionController {

    private static final Logger log = LoggerFactory.getLogger(FacialEmotionController.class);

    @Autowired
    private FacialEmotionService facialEmotionService;

    @Autowired
    private PythonIntegrationService pythonIntegrationService;

    /**
     * Detecta emociones faciales en una imagen
     */
    @Operation(summary = "Detectar emociones faciales", 
               description = "Detecta emociones faciales en una imagen y guarda el resultado")
    @PostMapping("/detect")
    public ResponseEntity<Map<String, Object>> detectFacialEmotions(
            @Parameter(description = "Datos de la imagen para detección de emociones") 
            @RequestBody Map<String, Object> request) {
        
        log.info("POST /facial-emotions/detect - Detectando emociones faciales");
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
            log.debug("Llamando al servicio Python para detectar emociones...");
            Map<String, Object> pythonResponse = pythonIntegrationService.detectFacialEmotions(
                imageBase64, studentId, notes);
            
            log.debug("Respuesta del servicio Python: success={}, message={}", 
                pythonResponse.get("success"), pythonResponse.get("message"));

            if (!Boolean.TRUE.equals(pythonResponse.get("success"))) {
                log.warn("El servicio Python retornó error: {}", pythonResponse.get("message"));
                return ResponseEntity.badRequest().body(pythonResponse);
            }

            // Extraer datos de la respuesta
            @SuppressWarnings("unchecked")
            Map<String, Object> data = (Map<String, Object>) pythonResponse.get("data");
            
            log.debug("Datos recibidos del servicio Python: {}", data != null ? data.keySet() : "null");
            
            if (data == null) {
                log.warn("No se recibieron datos del servicio Python");
                return ResponseEntity.badRequest()
                    .body(Map.of("success", false, "message", "No se recibieron datos del servicio"));
            }

            // Crear DTO para guardar en la base de datos
            FacialEmotionRecordDTO dto = new FacialEmotionRecordDTO();
            dto.setEmotionDetected((String) data.get("emotion"));
            
            Object confidence = data.get("confidence");
            if (confidence instanceof Number) {
                dto.setConfidenceScore(((Number) confidence).doubleValue());
            }
            
            @SuppressWarnings("unchecked")
            Map<String, Double> allEmotions = (Map<String, Double>) data.get("all_emotions");
            dto.setAllEmotions(allEmotions);
            
            @SuppressWarnings("unchecked")
            List<Integer> faceLocationList = (List<Integer>) data.get("face_location");
            if (faceLocationList != null) {
                dto.setFaceLocation(faceLocationList.toArray(new Integer[0]));
            }
            
            dto.setImagePath((String) data.get("image_path"));
            dto.setImageBase64(imageBase64);
            dto.setStudentId(studentId);
            dto.setNotes(notes);

            // Guardar en la base de datos
            FacialEmotionRecordDTO saved = facialEmotionService.createFacialEmotionRecord(dto);

            // Actualizar respuesta con el ID del registro guardado
            data.put("id", saved.getId());
            pythonResponse.put("data", data);

            log.info("POST /facial-emotions/detect - Emoción facial detectada y guardada: {}", saved.getId());
            return ResponseEntity.ok(pythonResponse);

        } catch (Exception e) {
            log.error("Error detectando emociones faciales: {}", e.getMessage(), e);
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                .body(Map.of("success", false, "message", "Error interno: " + e.getMessage()));
        }
    }

    /**
     * Obtiene todas las emociones faciales
     */
    @Operation(summary = "Obtener historial de emociones faciales", 
               description = "Retorna el historial de todas las emociones faciales detectadas")
    @GetMapping
    public ResponseEntity<List<FacialEmotionRecordDTO>> getAllFacialEmotions(
            @Parameter(description = "ID del estudiante para filtrar") 
            @RequestParam(required = false) String studentId,
            @Parameter(description = "Límite de resultados") 
            @RequestParam(defaultValue = "100") int limit,
            @Parameter(description = "Desplazamiento para paginación") 
            @RequestParam(defaultValue = "0") int offset) {
        
        log.info("GET /facial-emotions - Obteniendo emociones faciales (studentId: {}, limit: {}, offset: {})", 
            studentId, limit, offset);
        
        try {
            List<FacialEmotionRecordDTO> emotions;
            
            if (studentId != null && !studentId.isEmpty()) {
                emotions = facialEmotionService.getFacialEmotionsByStudent(studentId);
            } else {
                emotions = facialEmotionService.getFacialEmotions(limit, offset);
            }
            
            log.info("GET /facial-emotions - Encontradas {} emociones faciales", emotions.size());
            return ResponseEntity.ok(emotions);
            
        } catch (Exception e) {
            log.error("Error obteniendo emociones faciales: {}", e.getMessage(), e);
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).build();
        }
    }

    /**
     * Obtiene una emoción facial por ID
     */
    @Operation(summary = "Obtener emoción facial por ID", 
               description = "Retorna los detalles de una emoción facial específica")
    @GetMapping("/{id}")
    public ResponseEntity<FacialEmotionRecordDTO> getFacialEmotionById(
            @Parameter(description = "ID de la emoción facial") 
            @PathVariable String id) {
        
        log.info("GET /facial-emotions/{} - Obteniendo emoción facial", id);
        
        try {
            Optional<FacialEmotionRecordDTO> emotion = facialEmotionService.getFacialEmotionById(id);
            
            if (emotion.isPresent()) {
                return ResponseEntity.ok(emotion.get());
            } else {
                return ResponseEntity.notFound().build();
            }
            
        } catch (Exception e) {
            log.error("Error obteniendo emoción facial: {}", e.getMessage(), e);
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).build();
        }
    }
}

