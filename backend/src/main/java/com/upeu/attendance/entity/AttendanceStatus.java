package com.upeu.attendance.entity;

/**
 * Enum para estados de asistencia
 */
public enum AttendanceStatus {
    PRESENT("Presente"),
    ABSENT("Ausente"),
    LATE("Tardanza"),
    EXCUSED("Justificado");

    private final String description;

    AttendanceStatus(String description) {
        this.description = description;
    }

    public String getDescription() {
        return description;
    }
}
