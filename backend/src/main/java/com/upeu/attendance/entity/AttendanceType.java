package com.upeu.attendance.entity;

/**
 * Enum para tipos de asistencia
 */
public enum AttendanceType {
    MANUAL("Manual"),
    FACIAL_RECOGNITION("Reconocimiento Facial"),
    QR_CODE("Código QR"),
    BIOMETRIC("Biométrico");

    private final String description;

    AttendanceType(String description) {
        this.description = description;
    }

    public String getDescription() {
        return description;
    }
}
