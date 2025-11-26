package com.upeu.attendance.dto;

import java.time.LocalDateTime;

import com.upeu.attendance.entity.AttendanceStatus;
import com.upeu.attendance.entity.AttendanceType;

import jakarta.validation.constraints.NotNull;

/**
 * DTO para transferencia de datos de Asistencia
 */
public class AttendanceDTO {

    private Long id;
    private Long studentId;
    private String studentName;
    private String studentCode;
    
    @NotNull(message = "La fecha y hora son obligatorias")
    private LocalDateTime attendanceDateTime;
    
    @NotNull(message = "El tipo de asistencia es obligatorio")
    private AttendanceType type;
    
    @NotNull(message = "El estado de asistencia es obligatorio")
    private AttendanceStatus status;
    
    private String emotionDetected;
    private Double emotionConfidence;
    private String notes;
    private String imagePath;
    private LocalDateTime createdAt;

    // Constructores
    public AttendanceDTO() {}

    public AttendanceDTO(Long studentId, LocalDateTime attendanceDateTime, 
                        AttendanceType type, AttendanceStatus status) {
        this.studentId = studentId;
        this.attendanceDateTime = attendanceDateTime;
        this.type = type;
        this.status = status;
    }

    // Getters y Setters
    public Long getId() {
        return id;
    }

    public void setId(Long id) {
        this.id = id;
    }

    public Long getStudentId() {
        return studentId;
    }

    public void setStudentId(Long studentId) {
        this.studentId = studentId;
    }

    public String getStudentName() {
        return studentName;
    }

    public void setStudentName(String studentName) {
        this.studentName = studentName;
    }

    public String getStudentCode() {
        return studentCode;
    }

    public void setStudentCode(String studentCode) {
        this.studentCode = studentCode;
    }

    public LocalDateTime getAttendanceDateTime() {
        return attendanceDateTime;
    }

    public void setAttendanceDateTime(LocalDateTime attendanceDateTime) {
        this.attendanceDateTime = attendanceDateTime;
    }

    public AttendanceType getType() {
        return type;
    }

    public void setType(AttendanceType type) {
        this.type = type;
    }

    public AttendanceStatus getStatus() {
        return status;
    }

    public void setStatus(AttendanceStatus status) {
        this.status = status;
    }

    public String getEmotionDetected() {
        return emotionDetected;
    }

    public void setEmotionDetected(String emotionDetected) {
        this.emotionDetected = emotionDetected;
    }

    public Double getEmotionConfidence() {
        return emotionConfidence;
    }

    public void setEmotionConfidence(Double emotionConfidence) {
        this.emotionConfidence = emotionConfidence;
    }

    public String getNotes() {
        return notes;
    }

    public void setNotes(String notes) {
        this.notes = notes;
    }

    public String getImagePath() {
        return imagePath;
    }

    public void setImagePath(String imagePath) {
        this.imagePath = imagePath;
    }

    public LocalDateTime getCreatedAt() {
        return createdAt;
    }

    public void setCreatedAt(LocalDateTime createdAt) {
        this.createdAt = createdAt;
    }

    @Override
    public String toString() {
        return "AttendanceDTO{" +
                "id=" + id +
                ", studentId=" + studentId +
                ", studentName='" + studentName + '\'' +
                ", attendanceDateTime=" + attendanceDateTime +
                ", type=" + type +
                ", status=" + status +
                ", emotionDetected='" + emotionDetected + '\'' +
                '}';
    }
}
