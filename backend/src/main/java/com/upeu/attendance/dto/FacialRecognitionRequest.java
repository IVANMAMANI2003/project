package com.upeu.attendance.dto;

import jakarta.validation.constraints.NotNull;

/**
 * DTO para solicitud de reconocimiento facial
 */
public class FacialRecognitionRequest {

    @NotNull(message = "La imagen es obligatoria")
    private String imageBase64;

    private String notes;

    // Constructores
    public FacialRecognitionRequest() {}

    public FacialRecognitionRequest(String imageBase64) {
        this.imageBase64 = imageBase64;
    }

    public FacialRecognitionRequest(String imageBase64, String notes) {
        this.imageBase64 = imageBase64;
        this.notes = notes;
    }

    // Getters y Setters
    public String getImageBase64() {
        return imageBase64;
    }

    public void setImageBase64(String imageBase64) {
        this.imageBase64 = imageBase64;
    }

    public String getNotes() {
        return notes;
    }

    public void setNotes(String notes) {
        this.notes = notes;
    }

    @Override
    public String toString() {
        return "FacialRecognitionRequest{" +
                "imageBase64='" + (imageBase64 != null ? "[BASE64_DATA]" : "null") + '\'' +
                ", notes='" + notes + '\'' +
                '}';
    }
}
