package com.upeu.attendance.service;

import java.time.LocalDateTime;
import java.util.List;
import java.util.stream.Collectors;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.upeu.attendance.dto.AttendanceDTO;
import com.upeu.attendance.entity.Attendance;
import com.upeu.attendance.entity.Student;
import com.upeu.attendance.repository.AttendanceRepository;
import com.upeu.attendance.repository.StudentRepository;

/**
 * Servicio para gestión de asistencias
 */
@Service
@Transactional
public class AttendanceService {

    @Autowired
    private AttendanceRepository attendanceRepository;

    @Autowired
    private StudentRepository studentRepository;

    /**
     * Crea una nueva asistencia
     */
    public AttendanceDTO createAttendance(AttendanceDTO attendanceDTO) {
        // Convertir Long a String para buscar el estudiante
        String studentIdStr = attendanceDTO.getStudentId() != null ? 
            attendanceDTO.getStudentId().toString() : null;
        
        if (studentIdStr == null) {
            throw new RuntimeException("El ID del estudiante es obligatorio");
        }
        
        // Verificar que el estudiante existe
        Student student = studentRepository.findById(studentIdStr)
                .orElseThrow(() -> new RuntimeException("Estudiante no encontrado con ID: " + studentIdStr));

        // Verificar si ya existe asistencia para hoy
        if (attendanceRepository.existsByStudentAndDate(studentIdStr, LocalDateTime.now())) {
            throw new RuntimeException("El estudiante ya tiene asistencia registrada para hoy");
        }

        // Crear entidad
        Attendance attendance = new Attendance();
        attendance.setStudent(student);
        attendance.setAttendanceDateTime(attendanceDTO.getAttendanceDateTime());
        attendance.setType(attendanceDTO.getType());
        attendance.setStatus(attendanceDTO.getStatus());
        attendance.setEmotionDetected(attendanceDTO.getEmotionDetected());
        attendance.setEmotionConfidence(attendanceDTO.getEmotionConfidence());
        attendance.setNotes(attendanceDTO.getNotes());
        attendance.setImagePath(attendanceDTO.getImagePath());

        // Guardar
        Attendance savedAttendance = attendanceRepository.save(attendance);
        return convertToDTO(savedAttendance);
    }

    /**
     * Obtiene asistencias por estudiante
     */
    public List<AttendanceDTO> getAttendancesByStudent(Long studentId) {
        String studentIdStr = studentId != null ? studentId.toString() : null;
        if (studentIdStr == null) {
            return List.of();
        }
        return attendanceRepository.findByStudentIdOrderByAttendanceDateTimeDesc(studentIdStr)
                .stream()
                .map(this::convertToDTO)
                .collect(Collectors.toList());
    }

    /**
     * Obtiene asistencias por rango de fechas
     */
    public List<AttendanceDTO> getAttendancesByDateRange(LocalDateTime startDate, LocalDateTime endDate) {
        return attendanceRepository.findByAttendanceDateTimeBetween(startDate, endDate)
                .stream()
                .map(this::convertToDTO)
                .collect(Collectors.toList());
    }

    /**
     * Obtiene estadísticas de asistencias
     */
    public Object getAttendanceStatistics(LocalDateTime startDate, LocalDateTime endDate) {
        // Estadísticas por estado
        List<Object[]> statusStats = attendanceRepository.countByStatusAndDateRange(startDate, endDate);
        
        // Total de asistencias
        long totalAttendances = attendanceRepository.findByAttendanceDateTimeBetween(startDate, endDate).size();
        
        // Asistencias con emociones
        List<Attendance> attendancesWithEmotions = attendanceRepository.findWithEmotionsByDateRange(startDate, endDate);
        
        return new Object() {
            public final List<Object[]> byStatus = statusStats;
            public final long total = totalAttendances;
            public final long withEmotions = attendancesWithEmotions.size();
            public final LocalDateTime start = startDate;
            public final LocalDateTime end = endDate;
        };
    }

    /**
     * Obtiene estadísticas de emociones
     */
    public Object getEmotionStatistics(LocalDateTime startDate, LocalDateTime endDate) {
        List<Object[]> emotionStats = attendanceRepository.getEmotionStatistics(startDate, endDate);
        
        return new Object() {
            public final List<Object[]> emotions = emotionStats;
            public final LocalDateTime start = startDate;
            public final LocalDateTime end = endDate;
        };
    }

    /**
     * Convierte entidad a DTO
     */
    private AttendanceDTO convertToDTO(Attendance attendance) {
        AttendanceDTO dto = new AttendanceDTO();
        
        // Convertir String ID a Long usando hash code
        // Nota: Esto es una conversión aproximada, los IDs reales son String (UUID)
        if (attendance.getId() != null) {
            dto.setId((long) Math.abs(attendance.getId().hashCode()));
        }
        
        // Convertir String studentId a Long usando hash code
        if (attendance.getStudent() != null && attendance.getStudent().getId() != null) {
            dto.setStudentId((long) Math.abs(attendance.getStudent().getId().hashCode()));
        }
        
        dto.setStudentName(attendance.getStudent() != null ? attendance.getStudent().getFullName() : null);
        dto.setStudentCode(attendance.getStudent() != null ? attendance.getStudent().getStudentCode() : null);
        dto.setAttendanceDateTime(attendance.getAttendanceDateTime());
        dto.setType(attendance.getType());
        dto.setStatus(attendance.getStatus());
        dto.setEmotionDetected(attendance.getEmotionDetected());
        dto.setEmotionConfidence(attendance.getEmotionConfidence());
        dto.setNotes(attendance.getNotes());
        dto.setImagePath(attendance.getImagePath());
        dto.setCreatedAt(attendance.getCreatedAt());
        return dto;
    }
}
