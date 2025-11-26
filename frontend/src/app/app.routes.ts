import { Routes } from '@angular/router';

export const routes: Routes = [
  {
    path: '',
    redirectTo: '/dashboard',
    pathMatch: 'full'
  },
  {
    path: 'dashboard',
    loadComponent: () => import('./dashboard/dashboard.component').then(m => m.DashboardComponent)
  },
  {
    path: 'students',
    loadComponent: () => import('./students/students.component').then(m => m.StudentsComponent)
  },
  {
    path: 'attendance',
    loadComponent: () => import('./attendance/attendance.component').then(m => m.AttendanceComponent)
  },
  {
    path: 'facial-attendance',
    loadComponent: () => import('./facial-attendance/facial-attendance-new.component').then(m => m.FacialAttendanceNewComponent)
  },
  {
    path: 'reports',
    loadComponent: () => import('./reports/reports.component').then(m => m.ReportsComponent)
  },
  {
    path: 'student-registration',
    loadComponent: () => import('./student-registration/student-registration.component').then(m => m.StudentRegistrationComponent)
  },
  {
    path: 'voice-recognition',
    loadComponent: () => import('./voice-recognition/voice-recognition.component').then(m => m.VoiceRecognitionComponent)
  },
  {
    path: 'cnn-emotion-analysis',
    loadComponent: () => import('./cnn-emotion-analysis/cnn-emotion-analysis.component').then(m => m.CNNEmotionAnalysisComponent)
  },
  {
    path: 'facial-emotion-recognition',
    loadComponent: () => import('./facial-emotion-recognition/facial-emotion-recognition.component').then(m => m.FacialEmotionRecognitionComponent)
  },
  {
    path: 'cnn-face',
    loadComponent: () => import('./cnn-face-recognition/cnn-face-recognition.component').then(m => m.CnnFaceRecognitionComponent)
  },
  {
    path: '**',
    redirectTo: '/dashboard'
  }
];
