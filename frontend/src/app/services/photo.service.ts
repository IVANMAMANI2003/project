import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class PhotoService {
  private apiUrl = 'http://localhost:5000'; // Python API URL

  constructor(private http: HttpClient) {}

  getStudentPhoto(studentId: string): Observable<Blob> {
    return this.http.get(`${this.apiUrl}/student_photo/${studentId}`, { 
      responseType: 'blob' 
    });
  }

  getStudentPhotoUrl(studentId: string): string {
    // Usar el backend Spring Boot para obtener fotos
    return `http://localhost:8080/api/photos/student/${studentId}`;
  }

  // Obtener foto desde el dataset LFW
  getLFWPhoto(studentName: string): string {
    // Mapear nombres de estudiantes a carpetas del dataset
    const nameMapping: { [key: string]: string } = {
      'Aaron Peirsol': 'Aaron_Peirsol',
      'Abdoulaye Wade': 'Abdoulaye_Wade',
      'Abdullah Apellido': 'Abdullah',
      'Abdullah al-Attiyah': 'Abdullah_al-Attiyah',
      'Abdullah Gul': 'Abdullah_Gul',
      'Abel Pacheco': 'Abel_Pacheco',
      'Ivan Mamani': 'Ivan_Mamani',
      'George W Bush': 'George_W_Bush',
      'Bill Clinton': 'Bill_Clinton',
      'Angelina Jolie': 'Angelina_Jolie'
      // Agregar más mapeos según sea necesario
    };

    const folderName = nameMapping[studentName] || studentName.replace(' ', '_');
    return `assets/lfw-photos/${folderName}/${folderName}_0001.jpg`;
  }
}
