package com.upeu.attendance.integration;

import java.util.HashMap;
import java.util.Map;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.web.client.ResourceAccessException;
import org.springframework.web.client.RestTemplate;

import com.upeu.attendance.dto.FacialRecognitionResponse; 

/**
 * Servicio de integración con el sistema Python de reconocimiento facial
 */
@Service
public class PythonIntegrationService {

    private static final Logger log = LoggerFactory.getLogger(PythonIntegrationService.class);

    @Autowired
    private RestTemplate restTemplate;

    @Value("${python.service.url}")
    private String pythonServiceUrl;

    @Value("${python.service.timeout}")
    private int timeout;

    /**
     * Envía una imagen para reconocimiento facial
     */
    public FacialRecognitionResponse recognizeFace(String imageBase64) {
        try {
            String url = pythonServiceUrl + "/recognize";
            
            // Preparar headers
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);
            
            // Preparar body
            Map<String, Object> requestBody = new HashMap<>();
            requestBody.put("image_base64", imageBase64);
            
            HttpEntity<Map<String, Object>> request = new HttpEntity<>(requestBody, headers);
            
            // Realizar petición
            ResponseEntity<Map> response = restTemplate.postForEntity(url, request, Map.class);
            
            if (response.getStatusCode().is2xxSuccessful() && response.getBody() != null) {
                return parseResponse(response.getBody());
            } else {
                return new FacialRecognitionResponse(false, "Error en el servicio de reconocimiento");
            }
            
        } catch (ResourceAccessException e) {
            return new FacialRecognitionResponse(false, "Servicio de reconocimiento no disponible");
        } catch (Exception e) {
            return new FacialRecognitionResponse(false, "Error interno: " + e.getMessage());
        }
    }

    /**
     * Detecta emociones en una imagen
     */
    public FacialRecognitionResponse detectEmotions(String imageBase64) {
        try {
            String url = pythonServiceUrl + "/emotions";
            
            // Preparar headers
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);
            
            // Preparar body
            Map<String, Object> requestBody = new HashMap<>();
            requestBody.put("image_base64", imageBase64);
            
            HttpEntity<Map<String, Object>> request = new HttpEntity<>(requestBody, headers);
            
            // Realizar petición
            ResponseEntity<Map> response = restTemplate.postForEntity(url, request, Map.class);
            
            if (response.getStatusCode().is2xxSuccessful() && response.getBody() != null) {
                return parseEmotionResponse(response.getBody());
            } else {
                return new FacialRecognitionResponse(false, "Error en el servicio de emociones");
            }
            
        } catch (ResourceAccessException e) {
            return new FacialRecognitionResponse(false, "Servicio de emociones no disponible");
        } catch (Exception e) {
            return new FacialRecognitionResponse(false, "Error interno: " + e.getMessage());
        }
    }

    /**
     * Detecta emociones faciales usando el endpoint específico
     */
    public Map<String, Object> detectFacialEmotions(String imageBase64, String studentId, String notes) {
        try {
            String url = pythonServiceUrl + "/facial-emotions/detect";
            log.debug("Llamando a servicio Python: {}", url);
            
            // Preparar headers
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);
            
            // Preparar body
            Map<String, Object> requestBody = new HashMap<>();
            requestBody.put("image_base64", imageBase64);
            if (studentId != null) {
                requestBody.put("student_id", studentId);
            }
            if (notes != null) {
                requestBody.put("notes", notes);
            }
            
            log.debug("Request body keys: {}", requestBody.keySet());
            log.debug("Image base64 length: {}", imageBase64 != null ? imageBase64.length() : 0);
            
            HttpEntity<Map<String, Object>> request = new HttpEntity<>(requestBody, headers);
            
            // Realizar petición
            log.debug("Enviando petición POST a Python API...");
            ResponseEntity<Map> response = restTemplate.postForEntity(url, request, Map.class);
            
            log.debug("Respuesta recibida - Status: {}, Body: {}", response.getStatusCode(), response.getBody());
            
            if (response.getStatusCode().is2xxSuccessful() && response.getBody() != null) {
                return response.getBody();
            } else {
                log.warn("Respuesta no exitosa del servicio Python - Status: {}", response.getStatusCode());
                Map<String, Object> errorResponse = new HashMap<>();
                errorResponse.put("success", false);
                errorResponse.put("message", "Error en el servicio de emociones faciales - Status: " + response.getStatusCode());
                return errorResponse;
            }
            
        } catch (ResourceAccessException e) {
            log.error("Error de conexión con servicio Python: {}", e.getMessage(), e);
            Map<String, Object> errorResponse = new HashMap<>();
            errorResponse.put("success", false);
            errorResponse.put("message", "Servicio de emociones faciales no disponible: " + e.getMessage());
            return errorResponse;
        } catch (Exception e) {
            log.error("Error inesperado llamando al servicio Python: {}", e.getMessage(), e);
            Map<String, Object> errorResponse = new HashMap<>();
            errorResponse.put("success", false);
            errorResponse.put("message", "Error interno: " + e.getMessage());
            return errorResponse;
        }
    }

    /**
     * Detecta emociones faciales usando el modelo CNN ResNet50
     */
    public Map<String, Object> detectCnnEmotions(String imageBase64, String studentId, String notes) {
        try {
            String url = pythonServiceUrl + "/cnn-face/detect";
            log.debug("Llamando a servicio Python: {}", url);
            
            // Preparar headers
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);
            
            // Preparar body
            Map<String, Object> requestBody = new HashMap<>();
            requestBody.put("image_base64", imageBase64);
            if (studentId != null) {
                requestBody.put("student_id", studentId);
            }
            if (notes != null) {
                requestBody.put("notes", notes);
            }
            
            log.debug("Request body keys: {}", requestBody.keySet());
            log.debug("Image base64 length: {}", imageBase64 != null ? imageBase64.length() : 0);
            
            HttpEntity<Map<String, Object>> request = new HttpEntity<>(requestBody, headers);
            
            // Realizar petición
            log.debug("Enviando petición POST a Python API...");
            ResponseEntity<Map> response = restTemplate.postForEntity(url, request, Map.class);
            
            log.debug("Respuesta recibida - Status: {}, Body: {}", response.getStatusCode(), response.getBody());
            
            if (response.getStatusCode().is2xxSuccessful() && response.getBody() != null) {
                return response.getBody();
            } else {
                log.warn("Respuesta no exitosa del servicio Python - Status: {}", response.getStatusCode());
                Map<String, Object> errorResponse = new HashMap<>();
                errorResponse.put("success", false);
                errorResponse.put("message", "Error en el servicio CNN - Status: " + response.getStatusCode());
                return errorResponse;
            }
            
        } catch (ResourceAccessException e) {
            log.error("Error de conexión con servicio Python: {}", e.getMessage(), e);
            Map<String, Object> errorResponse = new HashMap<>();
            errorResponse.put("success", false);
            errorResponse.put("message", "Servicio CNN no disponible: " + e.getMessage());
            return errorResponse;
        } catch (Exception e) {
            log.error("Error inesperado llamando al servicio Python: {}", e.getMessage(), e);
            Map<String, Object> errorResponse = new HashMap<>();
            errorResponse.put("success", false);
            errorResponse.put("message", "Error interno: " + e.getMessage());
            return errorResponse;
        }
    }

    /**
     * Verifica si el servicio Python está disponible
     */
    public boolean isPythonServiceAvailable() {
        try {
            String url = pythonServiceUrl + "/health";
            ResponseEntity<String> response = restTemplate.getForEntity(url, String.class);
            return response.getStatusCode().is2xxSuccessful();
        } catch (Exception e) {
            return false;
        }
    }

    /**
     * Parsea la respuesta del reconocimiento facial
     */
    private FacialRecognitionResponse parseResponse(Map<String, Object> responseBody) {
        FacialRecognitionResponse response = new FacialRecognitionResponse();
        
        try {
            Boolean success = (Boolean) responseBody.get("success");
            response.setSuccess(success != null ? success : false);
            
            String message = (String) responseBody.get("message");
            response.setMessage(message);
            
            if (success != null && success) {
                Map<String, Object> data = (Map<String, Object>) responseBody.get("data");
                if (data != null) {
                    Object studentId = data.get("student_id");
                    if (studentId instanceof Number) {
                        response.setStudentId(((Number) studentId).longValue());
                    }
                    
                    response.setStudentName((String) data.get("student_name"));
                    response.setStudentCode((String) data.get("student_code"));
                    response.setEmotionDetected((String) data.get("emotion"));
                    
                    Object confidence = data.get("confidence");
                    if (confidence instanceof Number) {
                        response.setEmotionConfidence(((Number) confidence).doubleValue());
                    }
                    
                    response.setImagePath((String) data.get("image_path"));
                }
            }
            
        } catch (Exception e) {
            response.setSuccess(false);
            response.setMessage("Error al parsear respuesta: " + e.getMessage());
        }
        
        return response;
    }

    /**
     * Parsea la respuesta de detección de emociones
     */
    private FacialRecognitionResponse parseEmotionResponse(Map<String, Object> responseBody) {
        FacialRecognitionResponse response = new FacialRecognitionResponse();
        
        try {
            Boolean success = (Boolean) responseBody.get("success");
            response.setSuccess(success != null ? success : false);
            
            String message = (String) responseBody.get("message");
            response.setMessage(message);
            
            if (success != null && success) {
                Map<String, Object> data = (Map<String, Object>) responseBody.get("data");
                if (data != null) {
                    response.setEmotionDetected((String) data.get("emotion"));
                    
                    Object confidence = data.get("confidence");
                    if (confidence instanceof Number) {
                        response.setEmotionConfidence(((Number) confidence).doubleValue());
                    }
                }
            }
            
        } catch (Exception e) {
            response.setSuccess(false);
            response.setMessage("Error al parsear respuesta de emociones: " + e.getMessage());
        }
        
        return response;
    }
}
