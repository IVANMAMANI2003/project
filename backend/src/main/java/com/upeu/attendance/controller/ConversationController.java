package com.upeu.attendance.controller;

import java.util.List;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.upeu.attendance.dto.ConversationDTO;
import com.upeu.attendance.dto.ConversationTurnDTO;
import com.upeu.attendance.service.ConversationService;

/**
 * Controlador REST para gestión de conversaciones
 */
@RestController
@RequestMapping("/conversations")
@CrossOrigin(origins = {"http://localhost:4200", "http://127.0.0.1:4200"})
public class ConversationController {

    private static final Logger log = LoggerFactory.getLogger(ConversationController.class);

    @Autowired
    private ConversationService conversationService;

    /**
     * Crea una nueva conversación
     */
    @PostMapping
    public ResponseEntity<ConversationDTO> createConversation(@RequestBody ConversationDTO conversationDTO) {
        try {
            ConversationDTO created = conversationService.createConversation(conversationDTO);
            return ResponseEntity.status(HttpStatus.CREATED).body(created);
        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.BAD_REQUEST).build();
        }
    }

    /**
     * Guarda una conversación completa con todos sus turnos
     */
    @PostMapping("/complete")
    public ResponseEntity<ConversationDTO> saveCompleteConversation(@RequestBody ConversationDTO conversationDTO) {
        log.info("POST /api/conversations/complete - Guardando conversación con {} turnos", 
            conversationDTO.getTurns() != null ? conversationDTO.getTurns().size() : 0);
        try {
            ConversationDTO saved = conversationService.saveConversationWithTurns(conversationDTO);
            log.info("POST /api/conversations/complete - Conversación guardada exitosamente: {}", saved.getId());
            return ResponseEntity.status(HttpStatus.CREATED).body(saved);
        } catch (Exception e) {
            log.error("Error guardando conversación completa: {}", e.getMessage(), e);
            return ResponseEntity.status(HttpStatus.BAD_REQUEST).build();
        }
    }

    /**
     * Agrega un turno a una conversación existente
     */
    @PostMapping("/{conversationId}/turns")
    public ResponseEntity<ConversationTurnDTO> addTurn(
            @PathVariable String conversationId,
            @RequestBody ConversationTurnDTO turnDTO) {
        try {
            ConversationTurnDTO created = conversationService.addTurn(conversationId, turnDTO);
            return ResponseEntity.status(HttpStatus.CREATED).body(created);
        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.BAD_REQUEST).build();
        }
    }

    /**
     * Obtiene todas las conversaciones
     * Endpoint: GET /api/conversations
     */
    @GetMapping
    public ResponseEntity<List<ConversationDTO>> getAllConversations() {
        log.info("GET /api/conversations - Solicitando todas las conversaciones");
        try {
            List<ConversationDTO> conversations = conversationService.getAllConversations();
            log.info("GET /api/conversations - Encontradas {} conversaciones", conversations.size());
            return ResponseEntity.ok(conversations);
        } catch (Exception e) {
            log.error("Error obteniendo conversaciones: {}", e.getMessage(), e);
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).build();
        }
    }

    /**
     * Obtiene conversaciones por estudiante
     */
    @GetMapping("/student/{studentId}")
    public ResponseEntity<List<ConversationDTO>> getConversationsByStudent(@PathVariable String studentId) {
        try {
            List<ConversationDTO> conversations = conversationService.getConversationsByStudent(studentId);
            return ResponseEntity.ok(conversations);
        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).build();
        }
    }

    /**
     * Obtiene una conversación por ID
     */
    @GetMapping("/{id}")
    public ResponseEntity<ConversationDTO> getConversationById(@PathVariable String id) {
        try {
            ConversationDTO conversation = conversationService.getConversationById(id);
            return ResponseEntity.ok(conversation);
        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.NOT_FOUND).build();
        }
    }
}
