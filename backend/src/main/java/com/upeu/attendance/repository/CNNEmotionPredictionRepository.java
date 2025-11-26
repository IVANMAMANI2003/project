package com.upeu.attendance.repository;

import com.upeu.attendance.entity.CNNEmotionPrediction;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

/**
 * Repositorio para predicciones de emociones CNN-VGG16
 */
@Repository
public interface CNNEmotionPredictionRepository extends JpaRepository<CNNEmotionPrediction, String> {
    
    /**
     * Buscar predicciones por estudiante
     */
    List<CNNEmotionPrediction> findByStudentIdOrderByAnalysisTimestampDesc(String studentId);
    
    /**
     * Buscar predicciones por sesión de clase
     */
    List<CNNEmotionPrediction> findByClassSessionIdOrderByAnalysisTimestampDesc(String classSessionId);
    
    /**
     * Buscar predicciones por emoción
     */
    List<CNNEmotionPrediction> findByPredictedEmotionOrderByAnalysisTimestampDesc(String emotion);
    
    /**
     * Buscar predicciones en un rango de fechas
     */
    @Query("SELECT p FROM CNNEmotionPrediction p WHERE p.analysisTimestamp BETWEEN :startDate AND :endDate ORDER BY p.analysisTimestamp DESC")
    List<CNNEmotionPrediction> findByAnalysisTimestampBetween(
        @Param("startDate") LocalDateTime startDate, 
        @Param("endDate") LocalDateTime endDate
    );
    
    /**
     * Buscar predicciones por estudiante en un rango de fechas
     */
    @Query("SELECT p FROM CNNEmotionPrediction p WHERE p.studentId = :studentId AND p.analysisTimestamp BETWEEN :startDate AND :endDate ORDER BY p.analysisTimestamp DESC")
    List<CNNEmotionPrediction> findByStudentIdAndAnalysisTimestampBetween(
        @Param("studentId") String studentId,
        @Param("startDate") LocalDateTime startDate, 
        @Param("endDate") LocalDateTime endDate
    );
    
    /**
     * Buscar predicciones por sesión de clase en un rango de fechas
     */
    @Query("SELECT p FROM CNNEmotionPrediction p WHERE p.classSessionId = :classSessionId AND p.analysisTimestamp BETWEEN :startDate AND :endDate ORDER BY p.analysisTimestamp DESC")
    List<CNNEmotionPrediction> findByClassSessionIdAndAnalysisTimestampBetween(
        @Param("classSessionId") String classSessionId,
        @Param("startDate") LocalDateTime startDate, 
        @Param("endDate") LocalDateTime endDate
    );
    
    /**
     * Buscar predicciones con confianza mínima
     */
    @Query("SELECT p FROM CNNEmotionPrediction p WHERE p.confidenceScore >= :minConfidence ORDER BY p.analysisTimestamp DESC")
    List<CNNEmotionPrediction> findByConfidenceScoreGreaterThanEqual(@Param("minConfidence") Double minConfidence);
    
    /**
     * Buscar predicciones por tipo de contexto
     */
    List<CNNEmotionPrediction> findByContextTypeOrderByAnalysisTimestampDesc(String contextType);
    
    /**
     * Buscar predicciones por tipo de modelo
     */
    List<CNNEmotionPrediction> findByModelTypeOrderByAnalysisTimestampDesc(String modelType);
    
    /**
     * Buscar predicciones verificadas
     */
    List<CNNEmotionPrediction> findByIsVerifiedOrderByAnalysisTimestampDesc(Boolean isVerified);
    
    /**
     * Contar predicciones por emoción
     */
    @Query("SELECT p.predictedEmotion, COUNT(p) FROM CNNEmotionPrediction p GROUP BY p.predictedEmotion")
    List<Object[]> countByEmotion();
    
    /**
     * Contar predicciones por emoción en un rango de fechas
     */
    @Query("SELECT p.predictedEmotion, COUNT(p) FROM CNNEmotionPrediction p WHERE p.analysisTimestamp BETWEEN :startDate AND :endDate GROUP BY p.predictedEmotion")
    List<Object[]> countByEmotionAndDateRange(
        @Param("startDate") LocalDateTime startDate, 
        @Param("endDate") LocalDateTime endDate
    );
    
    /**
     * Obtener estadísticas de confianza por emoción
     */
    @Query("SELECT p.predictedEmotion, AVG(p.confidenceScore), MIN(p.confidenceScore), MAX(p.confidenceScore), COUNT(p) FROM CNNEmotionPrediction p GROUP BY p.predictedEmotion")
    List<Object[]> getConfidenceStatsByEmotion();
    
    /**
     * Buscar predicciones recientes (últimas N horas)
     */
    @Query("SELECT p FROM CNNEmotionPrediction p WHERE p.analysisTimestamp >= :since ORDER BY p.analysisTimestamp DESC")
    List<CNNEmotionPrediction> findRecentPredictions(@Param("since") LocalDateTime since);
    
    /**
     * Buscar predicciones con paginación
     */
    Page<CNNEmotionPrediction> findAllByOrderByAnalysisTimestampDesc(Pageable pageable);
    
    /**
     * Buscar predicciones por estudiante con paginación
     */
    Page<CNNEmotionPrediction> findByStudentIdOrderByAnalysisTimestampDesc(String studentId, Pageable pageable);
    
    /**
     * Buscar la última predicción de un estudiante
     */
    Optional<CNNEmotionPrediction> findFirstByStudentIdOrderByAnalysisTimestampDesc(String studentId);
    
    /**
     * Buscar predicciones por múltiples emociones
     */
    @Query("SELECT p FROM CNNEmotionPrediction p WHERE p.predictedEmotion IN :emotions ORDER BY p.analysisTimestamp DESC")
    List<CNNEmotionPrediction> findByPredictedEmotionIn(@Param("emotions") List<String> emotions);
    
    /**
     * Obtener resumen de actividad por día
     */
    @Query("SELECT DATE(p.analysisTimestamp), COUNT(p) FROM CNNEmotionPrediction p WHERE p.analysisTimestamp BETWEEN :startDate AND :endDate GROUP BY DATE(p.analysisTimestamp) ORDER BY DATE(p.analysisTimestamp)")
    List<Object[]> getDailyActivitySummary(
        @Param("startDate") LocalDateTime startDate, 
        @Param("endDate") LocalDateTime endDate
    );
}
