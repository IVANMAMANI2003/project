export interface Attendance {
  id?: number;
  studentId: number;
  studentName?: string;
  studentCode?: string;
  attendanceDateTime: string;
  type: 'MANUAL' | 'FACIAL_RECOGNITION' | 'QR_CODE' | 'BIOMETRIC';
  status: 'PRESENT' | 'ABSENT' | 'LATE' | 'EXCUSED';
  emotionDetected?: string;
  emotionConfidence?: number;
  notes?: string;
  imagePath?: string;
  createdAt?: string;
}
