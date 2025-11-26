package com.upeu.attendance.repository;

import java.time.LocalDateTime;
import java.util.List;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import com.upeu.attendance.entity.Attendance;
import com.upeu.attendance.entity.AttendanceStatus;
import com.upeu.attendance.entity.AttendanceType;

/**
 * Repositorio para la entidad Attendance
 */
@Repository
public interface AttendanceRepository extends JpaRepository<Attendance, String> {

    /**
     * Busca asistencias por estudiante
     */
    List<Attendance> findByStudentIdOrderByAttendanceDateTimeDesc(String studentId);

    /**
     * Busca asistencias por fecha
     */
    List<Attendance> findByAttendanceDateTimeBetween(LocalDateTime startDate, LocalDateTime endDate);

    /**
     * Busca asistencias por estudiante y fecha
     */
    List<Attendance> findByStudentIdAndAttendanceDateTimeBetween(
            String studentId, LocalDateTime startDate, LocalDateTime endDate);

    /**
     * Busca asistencias por tipo
     */
    List<Attendance> findByType(AttendanceType type);

    /**
     * Busca asistencias por estado
     */
    List<Attendance> findByStatus(AttendanceStatus status);

    /**
     * Cuenta asistencias por estudiante en un rango de fechas
     */
    @Query("SELECT COUNT(a) FROM Attendance a WHERE a.student.id = :studentId " +
           "AND a.attendanceDateTime BETWEEN :startDate AND :endDate")
    Long countByStudentAndDateRange(@Param("studentId") String studentId,
                                   @Param("startDate") LocalDateTime startDate,
                                   @Param("endDate") LocalDateTime endDate);

    /**
     * Cuenta asistencias por estado en un rango de fechas
     */
    @Query("SELECT a.status, COUNT(a) FROM Attendance a WHERE " +
           "a.attendanceDateTime BETWEEN :startDate AND :endDate " +
           "GROUP BY a.status")
    List<Object[]> countByStatusAndDateRange(@Param("startDate") LocalDateTime startDate,
                                           @Param("endDate") LocalDateTime endDate);

    /**
     * Busca asistencias con detección de emociones
     */
    @Query("SELECT a FROM Attendance a WHERE a.emotionDetected IS NOT NULL " +
           "AND a.attendanceDateTime BETWEEN :startDate AND :endDate")
    List<Attendance> findWithEmotionsByDateRange(@Param("startDate") LocalDateTime startDate,
                                                @Param("endDate") LocalDateTime endDate);

    /**
     * Estadísticas de emociones detectadas
     */
    @Query("SELECT a.emotionDetected, COUNT(a) FROM Attendance a WHERE " +
           "a.emotionDetected IS NOT NULL AND " +
           "a.attendanceDateTime BETWEEN :startDate AND :endDate " +
           "GROUP BY a.emotionDetected")
    List<Object[]> getEmotionStatistics(@Param("startDate") LocalDateTime startDate,
                                      @Param("endDate") LocalDateTime endDate);

    /**
     * Busca la última asistencia de un estudiante
     */
    @Query("SELECT a FROM Attendance a WHERE a.student.id = :studentId " +
           "ORDER BY a.attendanceDateTime DESC LIMIT 1")
    Attendance findLastAttendanceByStudent(@Param("studentId") String studentId);

    /**
     * Verifica si un estudiante ya tiene asistencia en una fecha específica
     */
    @Query("SELECT COUNT(a) > 0 FROM Attendance a WHERE a.student.id = :studentId " +
           "AND DATE(a.attendanceDateTime) = DATE(:date)")
    boolean existsByStudentAndDate(@Param("studentId") String studentId, 
                                  @Param("date") LocalDateTime date);
}
