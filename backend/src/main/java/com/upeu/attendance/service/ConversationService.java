package com.upeu.attendance.service;

import java.util.List;
import java.util.UUID;
import java.util.stream.Collectors;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.upeu.attendance.dto.ConversationDTO;
import com.upeu.attendance.dto.ConversationTurnDTO;
import com.upeu.attendance.entity.Conversation;
import com.upeu.attendance.entity.ConversationTurn;
import com.upeu.attendance.entity.Student;
import com.upeu.attendance.repository.ConversationRepository;
import com.upeu.attendance.repository.ConversationTurnRepository;
import com.upeu.attendance.repository.StudentRepository;

/**
 * Servicio para gestión de conversaciones
 */
@Service
@Transactional
public class ConversationService {

    private static final Logger log = LoggerFactory.getLogger(ConversationService.class);

    @Autowired
    private ConversationRepository conversationRepository;

    @Autowired
    private ConversationTurnRepository conversationTurnRepository;

    @Autowired
    private StudentRepository studentRepository;

    private final ObjectMapper objectMapper = new ObjectMapper();

    /**
     * Crea una nueva conversación
     */
    public ConversationDTO createConversation(ConversationDTO conversationDTO) {
        Conversation conversation = new Conversation();
        conversation.setId(UUID.randomUUID().toString());
        conversation.setTotalTurns(conversationDTO.getTotalTurns());
        conversation.setSummary(conversationDTO.getSummary());
        conversation.setIsActive(true);

        // Asociar estudiante si se proporciona
        if (conversationDTO.getStudentId() != null) {
            Student student = studentRepository.findById(conversationDTO.getStudentId())
                    .orElse(null);
            conversation.setStudent(student);
        }

        Conversation saved = conversationRepository.save(conversation);
        return convertToDTO(saved);
    }

    /**
     * Agrega un turno a una conversación
     */
    public ConversationTurnDTO addTurn(String conversationId, ConversationTurnDTO turnDTO) {
        Conversation conversation = conversationRepository.findById(conversationId)
                .orElseThrow(() -> new RuntimeException("Conversación no encontrada: " + conversationId));

        ConversationTurn turn = new ConversationTurn();
        turn.setId(UUID.randomUUID().toString());
        turn.setConversation(conversation);
        turn.setTurnNumber(turnDTO.getTurnNumber());
        turn.setUserText(turnDTO.getUserText());
        turn.setUserEmotion(turnDTO.getUserEmotion());
        turn.setEmotionConfidence(turnDTO.getEmotionConfidence());
        turn.setCombinedEmotion(turnDTO.getCombinedEmotion());
        // Análisis de texto
        turn.setTextSentiment(turnDTO.getTextSentiment());
        turn.setTextSentimentScore(turnDTO.getTextSentimentScore());
        turn.setTextEmotion(turnDTO.getTextEmotion());
        turn.setTextEmotionScore(turnDTO.getTextEmotionScore());
        turn.setTextPolarity(turnDTO.getTextPolarity());
        turn.setBotQuestion(turnDTO.getBotQuestion());
        turn.setOllamaModel(turnDTO.getOllamaModel());

        // Convertir allEmotionScores a JSON
        if (turnDTO.getAllEmotionScores() != null) {
            try {
                turn.setAllEmotionScores(objectMapper.writeValueAsString(turnDTO.getAllEmotionScores()));
            } catch (JsonProcessingException e) {
                turn.setAllEmotionScores("{}");
            }
        }

        // Convertir allTextSentimentScores a JSON
        if (turnDTO.getAllTextSentimentScores() != null) {
            try {
                turn.setAllTextSentimentScores(objectMapper.writeValueAsString(turnDTO.getAllTextSentimentScores()));
            } catch (JsonProcessingException e) {
                turn.setAllTextSentimentScores("{}");
            }
        }

        ConversationTurn saved = conversationTurnRepository.save(turn);
        return convertTurnToDTO(saved);
    }

    /**
     * Guarda una conversación completa con todos sus turnos
     */
    public ConversationDTO saveConversationWithTurns(ConversationDTO conversationDTO) {
        log.info("Guardando conversación completa con {} turnos", conversationDTO.getTotalTurns());
        
        // Crear conversación
        Conversation conversation = new Conversation();
        conversation.setId(UUID.randomUUID().toString());
        conversation.setTotalTurns(conversationDTO.getTotalTurns() != null ? conversationDTO.getTotalTurns() : 
            (conversationDTO.getTurns() != null ? conversationDTO.getTurns().size() : 0));
        conversation.setSummary(conversationDTO.getSummary());
        conversation.setIsActive(true);

        if (conversationDTO.getStudentId() != null) {
            Student student = studentRepository.findById(conversationDTO.getStudentId())
                    .orElse(null);
            conversation.setStudent(student);
        }

        Conversation savedConversation = conversationRepository.save(conversation);

        // Guardar turnos
        if (conversationDTO.getTurns() != null && !conversationDTO.getTurns().isEmpty()) {
            log.info("Guardando {} turnos para la conversación {}", conversationDTO.getTurns().size(), savedConversation.getId());
            for (ConversationTurnDTO turnDTO : conversationDTO.getTurns()) {
                ConversationTurn turn = new ConversationTurn();
                turn.setId(UUID.randomUUID().toString());
                turn.setConversation(savedConversation);
                turn.setTurnNumber(turnDTO.getTurnNumber());
                turn.setUserText(turnDTO.getUserText());
                turn.setUserEmotion(turnDTO.getUserEmotion());
                turn.setEmotionConfidence(turnDTO.getEmotionConfidence());
                turn.setCombinedEmotion(turnDTO.getCombinedEmotion());
                // Análisis de texto
                turn.setTextSentiment(turnDTO.getTextSentiment());
                turn.setTextSentimentScore(turnDTO.getTextSentimentScore());
                turn.setTextEmotion(turnDTO.getTextEmotion());
                turn.setTextEmotionScore(turnDTO.getTextEmotionScore());
                turn.setTextPolarity(turnDTO.getTextPolarity());
                turn.setBotQuestion(turnDTO.getBotQuestion());
                turn.setOllamaModel(turnDTO.getOllamaModel() != null ? turnDTO.getOllamaModel() : "deepseek-r1:8b");

                if (turnDTO.getAllEmotionScores() != null) {
                    try {
                        turn.setAllEmotionScores(objectMapper.writeValueAsString(turnDTO.getAllEmotionScores()));
                    } catch (JsonProcessingException e) {
                        log.warn("Error serializando allEmotionScores: {}", e.getMessage());
                        turn.setAllEmotionScores("{}");
                    }
                }

                if (turnDTO.getAllTextSentimentScores() != null) {
                    try {
                        turn.setAllTextSentimentScores(objectMapper.writeValueAsString(turnDTO.getAllTextSentimentScores()));
                    } catch (JsonProcessingException e) {
                        log.warn("Error serializando allTextSentimentScores: {}", e.getMessage());
                        turn.setAllTextSentimentScores("{}");
                    }
                }

                conversationTurnRepository.save(turn);
                log.debug("Turno {} guardado para conversación {}", turnDTO.getTurnNumber(), savedConversation.getId());
            }
            log.info("Todos los turnos guardados exitosamente");
        } else {
            log.warn("No hay turnos para guardar en la conversación {}", savedConversation.getId());
        }

        return convertToDTO(savedConversation);
    }

    /**
     * Obtiene todas las conversaciones
     */
    public List<ConversationDTO> getAllConversations() {
        log.info("Obteniendo todas las conversaciones activas");
        List<Conversation> conversations = conversationRepository.findByIsActiveTrueOrderByCreatedAtDesc();
        log.info("Encontradas {} conversaciones en BD", conversations.size());
        
        List<ConversationDTO> dtos = conversations.stream()
                .map(this::convertToDTO)
                .collect(Collectors.toList());
        
        log.info("Convertidas {} conversaciones a DTO", dtos.size());
        dtos.forEach(dto -> {
            log.debug("Conversación {}: {} turnos (total: {})", 
                dto.getId(), 
                dto.getTurns() != null ? dto.getTurns().size() : 0,
                dto.getTotalTurns());
        });
        
        return dtos;
    }

    /**
     * Obtiene conversaciones por estudiante
     */
    public List<ConversationDTO> getConversationsByStudent(String studentId) {
        return conversationRepository.findByStudentIdOrderByCreatedAtDesc(studentId)
                .stream()
                .map(this::convertToDTO)
                .collect(Collectors.toList());
    }

    /**
     * Obtiene una conversación por ID
     */
    public ConversationDTO getConversationById(String id) {
        Conversation conversation = conversationRepository.findById(id)
                .orElseThrow(() -> new RuntimeException("Conversación no encontrada: " + id));
        return convertToDTO(conversation);
    }

    /**
     * Convierte entidad a DTO
     */
    private ConversationDTO convertToDTO(Conversation conversation) {
        ConversationDTO dto = new ConversationDTO();
        dto.setId(conversation.getId());
        if (conversation.getStudent() != null) {
            dto.setStudentId(conversation.getStudent().getId());
            dto.setStudentName(conversation.getStudent().getFullName());
        }
        dto.setTotalTurns(conversation.getTotalTurns());
        dto.setSummary(conversation.getSummary());
        dto.setIsActive(conversation.getIsActive());
        dto.setCreatedAt(conversation.getCreatedAt());
        dto.setUpdatedAt(conversation.getUpdatedAt());

        // Convertir turnos
        if (conversation.getTurns() != null) {
            dto.setTurns(conversation.getTurns().stream()
                    .map(this::convertTurnToDTO)
                    .collect(Collectors.toList()));
        }

        return dto;
    }

    /**
     * Convierte turno a DTO
     */
    private ConversationTurnDTO convertTurnToDTO(ConversationTurn turn) {
        ConversationTurnDTO dto = new ConversationTurnDTO();
        dto.setId(turn.getId());
        dto.setConversationId(turn.getConversation().getId());
        dto.setTurnNumber(turn.getTurnNumber());
        dto.setUserText(turn.getUserText());
        dto.setUserEmotion(turn.getUserEmotion());
        dto.setEmotionConfidence(turn.getEmotionConfidence());
        dto.setCombinedEmotion(turn.getCombinedEmotion());
        // Análisis de texto
        dto.setTextSentiment(turn.getTextSentiment());
        dto.setTextSentimentScore(turn.getTextSentimentScore());
        dto.setTextEmotion(turn.getTextEmotion());
        dto.setTextEmotionScore(turn.getTextEmotionScore());
        dto.setTextPolarity(turn.getTextPolarity());
        dto.setBotQuestion(turn.getBotQuestion());
        dto.setOllamaModel(turn.getOllamaModel());
        dto.setCreatedAt(turn.getCreatedAt());

        // Parsear allEmotionScores desde JSON
        if (turn.getAllEmotionScores() != null && !turn.getAllEmotionScores().isEmpty()) {
            try {
                dto.setAllEmotionScores(objectMapper.readValue(
                        turn.getAllEmotionScores(),
                        objectMapper.getTypeFactory().constructMapType(
                                java.util.Map.class, String.class, Double.class)));
            } catch (JsonProcessingException e) {
                // Ignorar error de parsing
            }
        }

        // Parsear allTextSentimentScores desde JSON
        if (turn.getAllTextSentimentScores() != null && !turn.getAllTextSentimentScores().isEmpty()) {
            try {
                dto.setAllTextSentimentScores(objectMapper.readValue(
                        turn.getAllTextSentimentScores(),
                        objectMapper.getTypeFactory().constructMapType(
                                java.util.Map.class, String.class, Double.class)));
            } catch (JsonProcessingException e) {
                // Ignorar error de parsing
            }
        }

        return dto;
    }
}
