package com.upeu.attendance.repository;

import java.util.List;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import com.upeu.attendance.entity.CnnEmotionRecord;

/**
 * Repositorio para registros de emociones CNN
 */
@Repository
public interface CnnEmotionRecordRepository extends JpaRepository<CnnEmotionRecord, String> {
    
    /**
     * Obtiene todos los registros ordenados por fecha de detección descendente
     */
    List<CnnEmotionRecord> findAllByOrderByDetectionTimeDesc();
    
    /**
     * Obtiene registros por ID de estudiante usando la relación
     */
    @Query("SELECT c FROM CnnEmotionRecord c WHERE c.student.id = :studentId ORDER BY c.detectionTime DESC")
    List<CnnEmotionRecord> findByStudentId(@Param("studentId") String studentId);
}

