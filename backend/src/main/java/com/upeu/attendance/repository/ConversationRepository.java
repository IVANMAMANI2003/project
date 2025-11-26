package com.upeu.attendance.repository;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import com.upeu.attendance.entity.Conversation;

@Repository
public interface ConversationRepository extends JpaRepository<Conversation, String> {

    // Buscar conversaciones por estudiante con turnos cargados
    @Query("SELECT DISTINCT c FROM Conversation c LEFT JOIN FETCH c.turns WHERE c.student.id = :studentId ORDER BY c.createdAt DESC")
    List<Conversation> findByStudentIdOrderByCreatedAtDesc(@Param("studentId") String studentId);

    // Buscar conversaciones activas con turnos cargados
    @Query("SELECT DISTINCT c FROM Conversation c LEFT JOIN FETCH c.turns WHERE c.isActive = true ORDER BY c.createdAt DESC")
    List<Conversation> findByIsActiveTrueOrderByCreatedAtDesc();

    // Buscar conversaciones por rango de fechas
    @Query("SELECT DISTINCT c FROM Conversation c LEFT JOIN FETCH c.turns WHERE c.createdAt BETWEEN :startDate AND :endDate ORDER BY c.createdAt DESC")
    List<Conversation> findByDateRange(@Param("startDate") LocalDateTime startDate, 
                                       @Param("endDate") LocalDateTime endDate);

    // Contar conversaciones por estudiante
    Long countByStudentId(String studentId);

    // Buscar última conversación de un estudiante
    @Query("SELECT DISTINCT c FROM Conversation c LEFT JOIN FETCH c.turns WHERE c.student.id = :studentId ORDER BY c.createdAt DESC")
    Optional<Conversation> findFirstByStudentIdOrderByCreatedAtDesc(@Param("studentId") String studentId);
}
