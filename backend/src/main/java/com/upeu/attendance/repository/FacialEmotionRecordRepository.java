package com.upeu.attendance.repository;

import java.util.List;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import com.upeu.attendance.entity.FacialEmotionRecord;

/**
 * Repositorio para registros de emociones faciales
 */
@Repository
public interface FacialEmotionRecordRepository extends JpaRepository<FacialEmotionRecord, String> {

    /**
     * Obtiene todas las emociones faciales ordenadas por fecha de detección descendente
     */
    List<FacialEmotionRecord> findAllByOrderByDetectionTimeDesc();

    /**
     * Obtiene emociones faciales por estudiante usando la relación
     */
    @Query("SELECT f FROM FacialEmotionRecord f WHERE f.student.id = :studentId ORDER BY f.detectionTime DESC")
    List<FacialEmotionRecord> findByStudentId(@Param("studentId") String studentId);


    /**
     * Cuenta emociones faciales por estudiante
     */
    @Query("SELECT COUNT(f) FROM FacialEmotionRecord f WHERE f.student.id = :studentId")
    long countByStudentId(@Param("studentId") String studentId);
}

