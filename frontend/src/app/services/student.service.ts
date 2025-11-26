import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';
import { Student } from '../models/student.model';

@Injectable({
  providedIn: 'root'
})
export class StudentService {
  private apiUrl = 'http://localhost:8080/api/students';

  constructor(private http: HttpClient) {}

  getStudents(): Observable<Student[]> {
    return this.http.get<Student[]>(this.apiUrl);
  }

  getActiveStudents(): Observable<Student[]> {
    return this.http.get<Student[]>(`${this.apiUrl}/active`);
  }

  getStudentById(id: number): Observable<Student> {
    return this.http.get<Student>(`${this.apiUrl}/${id}`);
  }

  getStudentByCode(code: string): Observable<Student> {
    return this.http.get<Student>(`${this.apiUrl}/code/${code}`);
  }

  getStudentsByCycle(cycle: number): Observable<Student[]> {
    return this.http.get<Student[]>(`${this.apiUrl}/cycle/${cycle}`);
  }

  getStudentsByCareer(career: string): Observable<Student[]> {
    return this.http.get<Student[]>(`${this.apiUrl}/career/${career}`);
  }

  searchStudentsByName(name: string): Observable<Student[]> {
    return this.http.get<Student[]>(`${this.apiUrl}/search?name=${name}`);
  }

  createStudent(student: Student): Observable<Student> {
    return this.http.post<Student>(this.apiUrl, student);
  }

  updateStudent(id: number, student: Student): Observable<Student> {
    return this.http.put<Student>(`${this.apiUrl}/${id}`, student);
  }

  deleteStudent(id: number): Observable<void> {
    return this.http.delete<void>(`${this.apiUrl}/${id}`);
  }

  getStudentStatistics(): Observable<any> {
    return this.http.get<any>(`${this.apiUrl}/statistics`);
  }
}
