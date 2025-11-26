package com.upeu.attendance.service;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.stream.Collectors;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.upeu.attendance.dto.FacialEmotionRecordDTO;
import com.upeu.attendance.entity.FacialEmotionRecord;
import com.upeu.attendance.entity.Student;
import com.upeu.attendance.repository.FacialEmotionRecordRepository;
import com.upeu.attendance.repository.StudentRepository;

/**
 * Servicio para gestión de emociones faciales
 */
@Service
@Transactional
public class FacialEmotionService {

    @Autowired
    private FacialEmotionRecordRepository facialEmotionRecordRepository;

    @Autowired
    private StudentRepository studentRepository;

    private final ObjectMapper objectMapper = new ObjectMapper();

    /**
     * Crea un nuevo registro de emoción facial
     */
    public FacialEmotionRecordDTO createFacialEmotionRecord(FacialEmotionRecordDTO dto) {
        FacialEmotionRecord record = new FacialEmotionRecord();
        record.setId(UUID.randomUUID().toString());
        record.setEmotionDetected(dto.getEmotionDetected());
        record.setConfidenceScore(dto.getConfidenceScore());
        record.setDetectionTime(dto.getDetectionTime() != null ? dto.getDetectionTime() : LocalDateTime.now());
        record.setImagePath(dto.getImagePath());
        record.setImageBase64(dto.getImageBase64());
        record.setNotes(dto.getNotes());

        // Convertir allEmotions a JSON
        if (dto.getAllEmotions() != null) {
            try {
                record.setAllEmotions(objectMapper.writeValueAsString(dto.getAllEmotions()));
            } catch (Exception e) {
                // Ignorar error de serialización
            }
        }

        // Convertir faceLocation a JSON
        if (dto.getFaceLocation() != null) {
            try {
                record.setFaceLocation(objectMapper.writeValueAsString(dto.getFaceLocation()));
            } catch (Exception e) {
                // Ignorar error de serialización
            }
        }

        // Asignar estudiante si existe
        if (dto.getStudentId() != null) {
            Optional<Student> student = studentRepository.findById(dto.getStudentId());
            student.ifPresent(record::setStudent);
        }

        FacialEmotionRecord saved = facialEmotionRecordRepository.save(record);
        return convertToDTO(saved);
    }

    /**
     * Obtiene todas las emociones faciales
     */
    public List<FacialEmotionRecordDTO> getAllFacialEmotions() {
        return facialEmotionRecordRepository.findAllByOrderByDetectionTimeDesc().stream()
                .map(this::convertToDTO)
                .collect(Collectors.toList());
    }

    /**
     * Obtiene emociones faciales con paginación
     */
    public List<FacialEmotionRecordDTO> getFacialEmotions(int limit, int offset) {
        // Calcular página (evitar división por cero)
        int page = limit > 0 ? offset / limit : 0;
        Pageable pageable = PageRequest.of(page, limit > 0 ? limit : 100);
        return facialEmotionRecordRepository.findAll(pageable).stream()
                .map(this::convertToDTO)
                .collect(Collectors.toList());
    }

    /**
     * Obtiene emociones faciales por estudiante
     */
    public List<FacialEmotionRecordDTO> getFacialEmotionsByStudent(String studentId) {
        return facialEmotionRecordRepository.findByStudentId(studentId).stream()
                .map(this::convertToDTO)
                .collect(Collectors.toList());
    }

    /**
     * Obtiene una emoción facial por ID
     */
    public Optional<FacialEmotionRecordDTO> getFacialEmotionById(String id) {
        return facialEmotionRecordRepository.findById(id)
                .map(this::convertToDTO);
    }

    /**
     * Convierte entidad a DTO
     */
    private FacialEmotionRecordDTO convertToDTO(FacialEmotionRecord record) {
        FacialEmotionRecordDTO dto = new FacialEmotionRecordDTO();
        dto.setId(record.getId());
        dto.setEmotionDetected(record.getEmotionDetected());
        dto.setConfidenceScore(record.getConfidenceScore());
        dto.setDetectionTime(record.getDetectionTime());
        dto.setImagePath(record.getImagePath());
        dto.setImageBase64(record.getImageBase64());
        dto.setNotes(record.getNotes());
        dto.setCreatedAt(record.getCreatedAt());

        // Asignar estudiante si existe
        if (record.getStudent() != null) {
            dto.setStudentId(record.getStudent().getId());
            dto.setStudentName(record.getStudent().getFullName());
        }

        // Convertir allEmotions de JSON
        if (record.getAllEmotions() != null) {
            try {
                Map<String, Double> allEmotions = objectMapper.readValue(
                    record.getAllEmotions(),
                    new TypeReference<Map<String, Double>>() {}
                );
                dto.setAllEmotions(allEmotions);
            } catch (Exception e) {
                // Ignorar error de deserialización
            }
        }

        // Convertir faceLocation de JSON
        if (record.getFaceLocation() != null) {
            try {
                Integer[] faceLocation = objectMapper.readValue(
                    record.getFaceLocation(),
                    Integer[].class
                );
                dto.setFaceLocation(faceLocation);
            } catch (Exception e) {
                // Ignorar error de deserialización
            }
        }

        return dto;
    }
}

