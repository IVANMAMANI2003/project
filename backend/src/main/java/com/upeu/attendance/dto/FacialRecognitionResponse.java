package com.upeu.attendance.dto;

/**
 * DTO para respuesta de reconocimiento facial
 */
public class FacialRecognitionResponse {

    private boolean success;
    private String message;
    private Long studentId;
    private String studentName;
    private String studentCode;
    private String emotionDetected;
    private Double emotionConfidence;
    private String imagePath;

    // Constructores
    public FacialRecognitionResponse() {}

    public FacialRecognitionResponse(boolean success, String message) {
        this.success = success;
        this.message = message;
    }

    public FacialRecognitionResponse(boolean success, String message, 
                                   Long studentId, String studentName, 
                                   String studentCode, String emotionDetected, 
                                   Double emotionConfidence) {
        this.success = success;
        this.message = message;
        this.studentId = studentId;
        this.studentName = studentName;
        this.studentCode = studentCode;
        this.emotionDetected = emotionDetected;
        this.emotionConfidence = emotionConfidence;
    }

    // Getters y Setters
    public boolean isSuccess() {
        return success;
    }

    public void setSuccess(boolean success) {
        this.success = success;
    }

    public String getMessage() {
        return message;
    }

    public void setMessage(String message) {
        this.message = message;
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

    public String getImagePath() {
        return imagePath;
    }

    public void setImagePath(String imagePath) {
        this.imagePath = imagePath;
    }

    @Override
    public String toString() {
        return "FacialRecognitionResponse{" +
                "success=" + success +
                ", message='" + message + '\'' +
                ", studentId=" + studentId +
                ", studentName='" + studentName + '\'' +
                ", emotionDetected='" + emotionDetected + '\'' +
                '}';
    }
}
