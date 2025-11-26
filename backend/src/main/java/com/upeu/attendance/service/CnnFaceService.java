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
import com.upeu.attendance.dto.CnnEmotionRecordDTO;
import com.upeu.attendance.entity.CnnEmotionRecord;
import com.upeu.attendance.entity.Student;
import com.upeu.attendance.repository.CnnEmotionRecordRepository;
import com.upeu.attendance.repository.StudentRepository;

/**
 * Servicio para gestión de emociones detectadas con CNN ResNet50
 */
@Service
@Transactional
public class CnnFaceService {

    @Autowired
    private CnnEmotionRecordRepository cnnEmotionRecordRepository;

    @Autowired
    private StudentRepository studentRepository;

    private final ObjectMapper objectMapper = new ObjectMapper();

    /**
     * Crea un nuevo registro de emoción CNN
     */
    public CnnEmotionRecordDTO createCnnEmotionRecord(CnnEmotionRecordDTO dto) {
        CnnEmotionRecord record = new CnnEmotionRecord();
        record.setId(UUID.randomUUID().toString());
        record.setEmotionDetected(dto.getEmotionDetected());
        record.setConfidenceScore(dto.getConfidenceScore());
        record.setDetectionTime(dto.getDetectionTime() != null ? dto.getDetectionTime() : LocalDateTime.now());
        record.setImagePath(dto.getImagePath());
        record.setImageBase64(dto.getImageBase64());
        record.setModelVersion(dto.getModelVersion() != null ? dto.getModelVersion() : "resnet50");
        record.setNotes(dto.getNotes());

        // Convertir allEmotions a JSON
        if (dto.getAllEmotions() != null) {
            try {
                record.setAllEmotions(objectMapper.writeValueAsString(dto.getAllEmotions()));
            } catch (Exception e) {
                // Ignorar error de serialización
            }
        }

        // Convertir faceBox a JSON
        if (dto.getFaceBox() != null) {
            try {
                record.setFaceBox(objectMapper.writeValueAsString(dto.getFaceBox()));
            } catch (Exception e) {
                // Ignorar error de serialización
            }
        }

        // Asignar estudiante si existe
        if (dto.getStudentId() != null) {
            Optional<Student> student = studentRepository.findById(dto.getStudentId());
            student.ifPresent(record::setStudent);
        }

        CnnEmotionRecord saved = cnnEmotionRecordRepository.save(record);
        return convertToDTO(saved);
    }

    /**
     * Obtiene todas las emociones CNN
     */
    public List<CnnEmotionRecordDTO> getAllCnnEmotions() {
        return cnnEmotionRecordRepository.findAllByOrderByDetectionTimeDesc().stream()
                .map(this::convertToDTO)
                .collect(Collectors.toList());
    }

    /**
     * Obtiene emociones CNN con paginación
     */
    public List<CnnEmotionRecordDTO> getCnnEmotions(int limit, int offset) {
        int page = limit > 0 ? offset / limit : 0;
        Pageable pageable = PageRequest.of(page, limit > 0 ? limit : 100);
        return cnnEmotionRecordRepository.findAll(pageable).stream()
                .map(this::convertToDTO)
                .collect(Collectors.toList());
    }

    /**
     * Obtiene emociones CNN por estudiante
     */
    public List<CnnEmotionRecordDTO> getCnnEmotionsByStudent(String studentId) {
        return cnnEmotionRecordRepository.findByStudentId(studentId).stream()
                .map(this::convertToDTO)
                .collect(Collectors.toList());
    }

    /**
     * Obtiene una emoción CNN por ID
     */
    public Optional<CnnEmotionRecordDTO> getCnnEmotionById(String id) {
        return cnnEmotionRecordRepository.findById(id)
                .map(this::convertToDTO);
    }

    /**
     * Convierte entidad a DTO
     */
    private CnnEmotionRecordDTO convertToDTO(CnnEmotionRecord record) {
        CnnEmotionRecordDTO dto = new CnnEmotionRecordDTO();
        dto.setId(record.getId());
        dto.setEmotionDetected(record.getEmotionDetected());
        dto.setConfidenceScore(record.getConfidenceScore());
        dto.setDetectionTime(record.getDetectionTime());
        dto.setImagePath(record.getImagePath());
        dto.setImageBase64(record.getImageBase64());
        dto.setModelVersion(record.getModelVersion());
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

        // Convertir faceBox de JSON
        if (record.getFaceBox() != null) {
            try {
                Map<String, Integer> faceBox = objectMapper.readValue(
                    record.getFaceBox(),
                    new TypeReference<Map<String, Integer>>() {}
                );
                dto.setFaceBox(faceBox);
            } catch (Exception e) {
                // Ignorar error de deserialización
            }
        }

        return dto;
    }
}

