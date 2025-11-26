package com.upeu.attendance.repository;

import java.util.List;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import com.upeu.attendance.entity.ConversationTurn;

@Repository
public interface ConversationTurnRepository extends JpaRepository<ConversationTurn, String> {

    // Buscar turnos por conversación
    List<ConversationTurn> findByConversationIdOrderByTurnNumberAsc(String conversationId);

    // Buscar turnos por emoción
    List<ConversationTurn> findByUserEmotion(String emotion);
}
