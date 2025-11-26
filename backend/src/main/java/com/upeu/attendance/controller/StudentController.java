package com.upeu.attendance.controller;

import java.util.List;
import java.util.Optional;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.upeu.attendance.dto.StudentDTO;
import com.upeu.attendance.service.StudentService;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;

/**
 * Controlador REST para gestión de estudiantes
 */
@RestController
@RequestMapping("/students")
@Tag(name = "Estudiantes", description = "API para gestión de estudiantes")
public class StudentController {

    @Autowired
    private StudentService studentService;

    @Operation(summary = "Obtener todos los estudiantes", 
               description = "Retorna una lista de todos los estudiantes registrados")
    @GetMapping
    public ResponseEntity<List<StudentDTO>> getAllStudents() {
        try {
            List<StudentDTO> students = studentService.getAllStudents();
            return ResponseEntity.ok(students);
        } catch (Exception e) {
            e.printStackTrace();
            return ResponseEntity.status(500).build();
        }
    }

    @Operation(summary = "Obtener estudiantes activos", 
               description = "Retorna una lista de estudiantes activos")
    @GetMapping("/active")
    public ResponseEntity<List<StudentDTO>> getActiveStudents() {
        List<StudentDTO> students = studentService.getActiveStudents();
        return ResponseEntity.ok(students);
    }

    @Operation(summary = "Obtener estudiante por ID", 
               description = "Retorna un estudiante específico por su ID")
    @GetMapping("/{id}")
    public ResponseEntity<StudentDTO> getStudentById(
            @Parameter(description = "ID del estudiante") @PathVariable String id) {
        Optional<StudentDTO> student = studentService.getStudentById(id);
        return student.map(ResponseEntity::ok)
                     .orElse(ResponseEntity.notFound().build());
    }

    @Operation(summary = "Obtener estudiante por código", 
               description = "Retorna un estudiante específico por su código")
    @GetMapping("/code/{studentCode}")
    public ResponseEntity<StudentDTO> getStudentByCode(
            @Parameter(description = "Código del estudiante") @PathVariable String studentCode) {
        Optional<StudentDTO> student = studentService.getStudentByCode(studentCode);
        return student.map(ResponseEntity::ok)
                     .orElse(ResponseEntity.notFound().build());
    }

    @Operation(summary = "Obtener estudiantes por ciclo", 
               description = "Retorna estudiantes de un ciclo específico")
    @GetMapping("/cycle/{studyCycle}")
    public ResponseEntity<List<StudentDTO>> getStudentsByCycle(
            @Parameter(description = "Ciclo de estudio") @PathVariable Integer studyCycle) {
        List<StudentDTO> students = studentService.getStudentsByCycle(studyCycle);
        return ResponseEntity.ok(students);
    }

    @Operation(summary = "Obtener estudiantes por carrera", 
               description = "Retorna estudiantes de una carrera específica")
    @GetMapping("/career/{career}")
    public ResponseEntity<List<StudentDTO>> getStudentsByCareer(
            @Parameter(description = "Carrera") @PathVariable String career) {
        List<StudentDTO> students = studentService.getStudentsByCareer(career);
        return ResponseEntity.ok(students);
    }

    @Operation(summary = "Buscar estudiantes por nombre", 
               description = "Busca estudiantes por nombre o apellido")
    @GetMapping("/search")
    public ResponseEntity<List<StudentDTO>> searchStudentsByName(
            @Parameter(description = "Nombre a buscar") @RequestParam String name) {
        List<StudentDTO> students = studentService.searchStudentsByName(name);
        return ResponseEntity.ok(students);
    }

    @Operation(summary = "Crear nuevo estudiante", 
               description = "Registra un nuevo estudiante en el sistema")
    @PostMapping
    public ResponseEntity<StudentDTO> createStudent(
            @Parameter(description = "Datos del estudiante") @Valid @RequestBody StudentDTO studentDTO) {
        try {
            StudentDTO createdStudent = studentService.createStudent(studentDTO);
            return ResponseEntity.status(HttpStatus.CREATED).body(createdStudent);
        } catch (RuntimeException e) {
            return ResponseEntity.badRequest().build();
        }
    }

    @Operation(summary = "Actualizar estudiante", 
               description = "Actualiza los datos de un estudiante existente")
    @PutMapping("/{id}")
    public ResponseEntity<StudentDTO> updateStudent(
            @Parameter(description = "ID del estudiante") @PathVariable String id,
            @Parameter(description = "Datos actualizados del estudiante") @Valid @RequestBody StudentDTO studentDTO) {
        try {
            StudentDTO updatedStudent = studentService.updateStudent(id, studentDTO);
            return ResponseEntity.ok(updatedStudent);
        } catch (RuntimeException e) {
            return ResponseEntity.notFound().build();
        }
    }

    @Operation(summary = "Eliminar estudiante", 
               description = "Elimina un estudiante del sistema (soft delete)")
    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deleteStudent(
            @Parameter(description = "ID del estudiante") @PathVariable String id) {
        try {
            studentService.deleteStudent(id);
            return ResponseEntity.noContent().build();
        } catch (RuntimeException e) {
            return ResponseEntity.notFound().build();
        }
    }

    @Operation(summary = "Obtener estadísticas de estudiantes", 
               description = "Retorna estadísticas de estudiantes por ciclo y carrera")
    @GetMapping("/statistics")
    public ResponseEntity<Object> getStudentStatistics() {
        Object statistics = studentService.getStudentStatistics();
        return ResponseEntity.ok(statistics);
    }
}
