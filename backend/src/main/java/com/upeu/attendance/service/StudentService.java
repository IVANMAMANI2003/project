package com.upeu.attendance.service;

import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.upeu.attendance.dto.StudentDTO;
import com.upeu.attendance.entity.Student;
import com.upeu.attendance.repository.StudentRepository;

/**
 * Servicio para gestión de estudiantes
 */
@Service
@Transactional
public class StudentService {

    @Autowired
    private StudentRepository studentRepository;

    /**
     * Obtiene todos los estudiantes
     */
    public List<StudentDTO> getAllStudents() {
        return studentRepository.findAll().stream()
                .map(this::convertToDTO)
                .collect(Collectors.toList());
    }

    /**
     * Obtiene estudiantes activos
     */
    public List<StudentDTO> getActiveStudents() {
        return studentRepository.findByIsActiveTrue().stream()
                .map(this::convertToDTO)
                .collect(Collectors.toList());
    }

    /**
     * Obtiene un estudiante por ID
     */
    public Optional<StudentDTO> getStudentById(String id) {
        return studentRepository.findById(id)
                .map(this::convertToDTO);
    }

    /**
     * Obtiene un estudiante por código
     */
    public Optional<StudentDTO> getStudentByCode(String studentCode) {
        return studentRepository.findByStudentCode(studentCode)
                .map(this::convertToDTO);
    }

    /**
     * Obtiene estudiantes por ciclo de estudio
     */
    public List<StudentDTO> getStudentsByCycle(Integer studyCycle) {
        return studentRepository.findBySemester(studyCycle).stream()
                .map(this::convertToDTO)
                .collect(Collectors.toList());
    }

    /**
     * Obtiene estudiantes por carrera
     */
    public List<StudentDTO> getStudentsByCareer(String career) {
        return studentRepository.findByCareer(career).stream()
                .map(this::convertToDTO)
                .collect(Collectors.toList());
    }

    /**
     * Busca estudiantes por nombre
     */
    public List<StudentDTO> searchStudentsByName(String name) {
        return studentRepository.findByFirstNameContainingIgnoreCaseOrLastNameContainingIgnoreCase(name, name).stream()
                .map(this::convertToDTO)
                .collect(Collectors.toList());
    }

    /**
     * Crea un nuevo estudiante
     */
    public StudentDTO createStudent(StudentDTO studentDTO) {
        // Verificar si el código ya existe
        if (studentRepository.existsByStudentCode(studentDTO.getStudentCode())) {
            throw new RuntimeException("Ya existe un estudiante con el código: " + studentDTO.getStudentCode());
        }

        Student student = convertToEntity(studentDTO);
        Student savedStudent = studentRepository.save(student);
        return convertToDTO(savedStudent);
    }

    /**
     * Actualiza un estudiante existente
     */
    public StudentDTO updateStudent(String id, StudentDTO studentDTO) {
        Student existingStudent = studentRepository.findById(id)
                .orElseThrow(() -> new RuntimeException("Estudiante no encontrado con ID: " + id));

        // Verificar si el nuevo código ya existe (si es diferente)
        if (!existingStudent.getStudentCode().equals(studentDTO.getStudentCode()) &&
            studentRepository.existsByStudentCode(studentDTO.getStudentCode())) {
            throw new RuntimeException("Ya existe un estudiante con el código: " + studentDTO.getStudentCode());
        }

        // Actualizar campos
        existingStudent.setStudentCode(studentDTO.getStudentCode());
        existingStudent.setFirstName(studentDTO.getFirstName());
        existingStudent.setLastName(studentDTO.getLastName());
        existingStudent.setEmail(studentDTO.getEmail());
        existingStudent.setPhone(studentDTO.getPhone());
        existingStudent.setSemester(studentDTO.getSemester());
        existingStudent.setCareer(studentDTO.getCareer());
        existingStudent.setIsActive(studentDTO.getIsActive());

        Student updatedStudent = studentRepository.save(existingStudent);
        return convertToDTO(updatedStudent);
    }

    /**
     * Elimina un estudiante (soft delete)
     */
    public void deleteStudent(String id) {
        Student student = studentRepository.findById(id)
                .orElseThrow(() -> new RuntimeException("Estudiante no encontrado con ID: " + id));
        
        student.setIsActive(false);
        studentRepository.save(student);
    }

    /**
     * Obtiene estadísticas de estudiantes
     */
    public Object getStudentStatistics() {
        List<Object[]> cycleStats = studentRepository.countBySemester();
        List<Object[]> careerStats = studentRepository.countByCareer();
        
        return new Object() {
            public final List<Object[]> byCycle = cycleStats;   
            public final List<Object[]> byCareer = careerStats; 
            public final long total = studentRepository.count();
            public final long active = studentRepository.findByIsActiveTrue().size();
        };
    }

    /**
     * Convierte entidad a DTO
     */
    private StudentDTO convertToDTO(Student student) {
        StudentDTO dto = new StudentDTO();
        dto.setId(student.getId());
        dto.setStudentCode(student.getStudentCode());
        dto.setFirstName(student.getFirstName());
        dto.setLastName(student.getLastName());
        dto.setEmail(student.getEmail());
        dto.setPhone(student.getPhone());
        dto.setSemester(student.getSemester());
        dto.setCareer(student.getCareer());
        dto.setIsActive(student.getIsActive());
        dto.setCreatedAt(student.getCreatedAt());
        dto.setUpdatedAt(student.getUpdatedAt());
        return dto;
    }

    /**
     * Convierte DTO a entidad
     */
    private Student convertToEntity(StudentDTO dto) {
        Student student = new Student();
        student.setStudentCode(dto.getStudentCode());
        student.setFirstName(dto.getFirstName());
        student.setLastName(dto.getLastName());
        student.setEmail(dto.getEmail());
        student.setPhone(dto.getPhone());
        student.setSemester(dto.getSemester());
        student.setCareer(dto.getCareer());
        student.setIsActive(dto.getIsActive());
        return student;
    }
}
