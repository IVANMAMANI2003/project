package com.upeu.attendance.controller;

import java.time.LocalDateTime;
import java.util.List;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.upeu.attendance.dto.AttendanceDTO;
import com.upeu.attendance.dto.FacialRecognitionRequest;
import com.upeu.attendance.dto.FacialRecognitionResponse;
import com.upeu.attendance.entity.AttendanceStatus;
import com.upeu.attendance.entity.AttendanceType;
import com.upeu.attendance.integration.PythonIntegrationService;
import com.upeu.attendance.service.AttendanceService;
import com.upeu.attendance.service.StudentService;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;

/**
 * Controlador REST para gestión de asistencias
 */
@RestController
@RequestMapping("/attendance")
@Tag(name = "Asistencias", description = "API para gestión de asistencias")
public class AttendanceController {

    @Autowired
    private AttendanceService attendanceService;

    @Autowired
    private StudentService studentService;

    @Autowired
    private PythonIntegrationService pythonIntegrationService;

    @Operation(summary = "Tomar asistencia por reconocimiento facial", 
               description = "Registra asistencia usando reconocimiento facial y detección de emociones")
    @PostMapping("/facial")
    public ResponseEntity<FacialRecognitionResponse> takeFacialAttendance(
            @Parameter(description = "Datos de la imagen para reconocimiento") 
            @Valid @RequestBody FacialRecognitionRequest request) {
        
        try {
            // Verificar si el servicio Python está disponible
            if (!pythonIntegrationService.isPythonServiceAvailable()) {
                return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE)
                    .body(new FacialRecognitionResponse(false, "Servicio de reconocimiento no disponible"));
            }

            // Realizar reconocimiento facial
            FacialRecognitionResponse recognitionResponse = pythonIntegrationService.recognizeFace(request.getImageBase64());
            
            if (recognitionResponse.isSuccess() && recognitionResponse.getStudentId() != null) {
                // Registrar asistencia
                AttendanceDTO attendance = new AttendanceDTO();
                attendance.setStudentId(recognitionResponse.getStudentId());
                attendance.setAttendanceDateTime(LocalDateTime.now());
                attendance.setType(AttendanceType.FACIAL_RECOGNITION);
                attendance.setStatus(AttendanceStatus.PRESENT);
                attendance.setEmotionDetected(recognitionResponse.getEmotionDetected());
                attendance.setEmotionConfidence(recognitionResponse.getEmotionConfidence());
                attendance.setImagePath(recognitionResponse.getImagePath());
                attendance.setNotes(request.getNotes());

                AttendanceDTO savedAttendance = attendanceService.createAttendance(attendance);
                
                // Actualizar respuesta con datos de la asistencia
                recognitionResponse.setMessage("Asistencia registrada exitosamente");
                
                return ResponseEntity.ok(recognitionResponse);
            } else {
                return ResponseEntity.badRequest().body(recognitionResponse);
            }
            
        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                .body(new FacialRecognitionResponse(false, "Error interno: " + e.getMessage()));
        }
    }

    @Operation(summary = "Tomar asistencia manual", 
               description = "Registra asistencia de forma manual")
    @PostMapping("/manual")
    public ResponseEntity<AttendanceDTO> takeManualAttendance(
            @Parameter(description = "Datos de la asistencia manual") 
            @Valid @RequestBody AttendanceDTO attendanceDTO) {
        
        try {
            // Verificar que el estudiante existe
            if (!studentService.getStudentById(attendanceDTO.getStudentId().toString()).isPresent()) {
                return ResponseEntity.badRequest().build();
            }

            // Configurar datos de asistencia manual
            attendanceDTO.setType(AttendanceType.MANUAL);
            attendanceDTO.setAttendanceDateTime(LocalDateTime.now());
            
            if (attendanceDTO.getStatus() == null) {
                attendanceDTO.setStatus(AttendanceStatus.PRESENT);
            }

            AttendanceDTO savedAttendance = attendanceService.createAttendance(attendanceDTO);
            return ResponseEntity.status(HttpStatus.CREATED).body(savedAttendance);
            
        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).build();
        }
    }

    @Operation(summary = "Obtener asistencias por estudiante", 
               description = "Retorna el historial de asistencias de un estudiante")
    @GetMapping("/student/{studentId}")
    public ResponseEntity<List<AttendanceDTO>> getAttendancesByStudent(
            @Parameter(description = "ID del estudiante") @PathVariable Long studentId) {
        List<AttendanceDTO> attendances = attendanceService.getAttendancesByStudent(studentId);
        return ResponseEntity.ok(attendances);
    }

    @Operation(summary = "Obtener asistencias por fecha", 
               description = "Retorna asistencias en un rango de fechas")
    @GetMapping("/date-range")
    public ResponseEntity<List<AttendanceDTO>> getAttendancesByDateRange(
            @Parameter(description = "Fecha de inicio") @RequestParam String startDate,
            @Parameter(description = "Fecha de fin") @RequestParam String endDate) {
        try {
            LocalDateTime start = LocalDateTime.parse(startDate);
            LocalDateTime end = LocalDateTime.parse(endDate);
            List<AttendanceDTO> attendances = attendanceService.getAttendancesByDateRange(start, end);
            return ResponseEntity.ok(attendances);
        } catch (Exception e) {
            return ResponseEntity.badRequest().build();
        }
    }

    @Operation(summary = "Obtener estadísticas de asistencias", 
               description = "Retorna estadísticas de asistencias")
    @GetMapping("/statistics")
    public ResponseEntity<Object> getAttendanceStatistics(
            @Parameter(description = "Fecha de inicio") @RequestParam(required = false) String startDate,
            @Parameter(description = "Fecha de fin") @RequestParam(required = false) String endDate) {
        
        try {
            LocalDateTime start = startDate != null ? LocalDateTime.parse(startDate) : LocalDateTime.now().minusDays(30);
            LocalDateTime end = endDate != null ? LocalDateTime.parse(endDate) : LocalDateTime.now();
            
            Object statistics = attendanceService.getAttendanceStatistics(start, end);
            return ResponseEntity.ok(statistics);
        } catch (Exception e) {
            return ResponseEntity.badRequest().build();
        }
    }

    @Operation(summary = "Obtener estadísticas de emociones", 
               description = "Retorna estadísticas de emociones detectadas")
    @GetMapping("/emotions/statistics")
    public ResponseEntity<Object> getEmotionStatistics(
            @Parameter(description = "Fecha de inicio") @RequestParam(required = false) String startDate,
            @Parameter(description = "Fecha de fin") @RequestParam(required = false) String endDate) {
        
        try {
            LocalDateTime start = startDate != null ? LocalDateTime.parse(startDate) : LocalDateTime.now().minusDays(30);
            LocalDateTime end = endDate != null ? LocalDateTime.parse(endDate) : LocalDateTime.now();
            
            Object statistics = attendanceService.getEmotionStatistics(start, end);
            return ResponseEntity.ok(statistics);
        } catch (Exception e) {
            return ResponseEntity.badRequest().build();
        }
    }

    @Operation(summary = "Verificar estado del servicio Python", 
               description = "Verifica si el servicio de reconocimiento facial está disponible")
    @GetMapping("/python-service/status")
    public ResponseEntity<Object> getPythonServiceStatus() {
        boolean isAvailable = pythonIntegrationService.isPythonServiceAvailable();
        return ResponseEntity.ok(new Object() {
            public final boolean available = isAvailable;
            public final String message = isAvailable ? "Servicio disponible" : "Servicio no disponible";
        });
    }
}
