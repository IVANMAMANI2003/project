import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';
import { Attendance } from '../models/attendance.model';
import { FacialRecognitionRequest } from '../models/facial-recognition-request.model';

@Injectable({
  providedIn: 'root'
})
export class AttendanceService {
  private apiUrl = 'http://localhost:8080/api/attendance';

  constructor(private http: HttpClient) {}

  takeFacialAttendance(request: FacialRecognitionRequest): Observable<any> {
    return this.http.post<any>(`${this.apiUrl}/facial`, request);
  }

  takeManualAttendance(attendance: Attendance): Observable<Attendance> {
    return this.http.post<Attendance>(`${this.apiUrl}/manual`, attendance);
  }

  getAttendancesByStudent(studentId: number): Observable<Attendance[]> {
    return this.http.get<Attendance[]>(`${this.apiUrl}/student/${studentId}`);
  }

  getAttendancesByDateRange(startDate: string, endDate: string): Observable<Attendance[]> {
    return this.http.get<Attendance[]>(`${this.apiUrl}/date-range?startDate=${startDate}&endDate=${endDate}`);
  }

  getTodayAttendances(): Observable<Attendance[]> {
    const today = new Date().toISOString();
    return this.getAttendancesByDateRange(today, today);
  }

  getAttendanceStatistics(startDate?: string, endDate?: string): Observable<any> {
    let url = `${this.apiUrl}/statistics`;
    if (startDate && endDate) {
      url += `?startDate=${startDate}&endDate=${endDate}`;
    }
    return this.http.get<any>(url);
  }

  getEmotionStatistics(startDate?: string, endDate?: string): Observable<any> {
    let url = `${this.apiUrl}/emotions/statistics`;
    if (startDate && endDate) {
      url += `?startDate=${startDate}&endDate=${endDate}`;
    }
    return this.http.get<any>(url);
  }

  getPythonServiceStatus(): Observable<any> {
    return this.http.get<any>(`${this.apiUrl}/python-service/status`);
  }
}
