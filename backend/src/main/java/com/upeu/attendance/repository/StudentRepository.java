package com.upeu.attendance.repository;

import java.util.List;
import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import com.upeu.attendance.entity.Student;

/**
 * Repositorio para la entidad Student
 */
@Repository
public interface StudentRepository extends JpaRepository<Student, String> {

    /**
     * Busca un estudiante por código
     */
    Optional<Student> findByStudentCode(String studentCode);

    /**
     * Busca estudiantes por semestre
     */
    List<Student> findBySemester(Integer semester);

    /**
     * Busca estudiantes por carrera
     */
    List<Student> findByCareer(String career);


    /**
     * Busca estudiantes activos
     */
    List<Student> findByIsActiveTrue();

    /**
     * Busca estudiantes por semestre y carrera
     */
    List<Student> findBySemesterAndCareer(Integer semester, String career);

    /**
     * Busca estudiantes por nombre o apellido
     */
    @Query("SELECT s FROM Student s WHERE " +
           "LOWER(s.firstName) LIKE LOWER(CONCAT('%', :name, '%')) OR " +
           "LOWER(s.lastName) LIKE LOWER(CONCAT('%', :name, '%')) OR " +
           "LOWER(CONCAT(s.firstName, ' ', s.lastName)) LIKE LOWER(CONCAT('%', :name, '%'))")
    List<Student> findByNameContaining(@Param("name") String name);

    /**
     * Busca estudiantes por nombre o apellido (método alternativo)
     */
    List<Student> findByFirstNameContainingIgnoreCaseOrLastNameContainingIgnoreCase(String firstName, String lastName);

    /**
     * Cuenta estudiantes por semestre
     */
    @Query("SELECT s.semester, COUNT(s) FROM Student s WHERE s.isActive = true GROUP BY s.semester")
    List<Object[]> countBySemester();

    /**
     * Cuenta estudiantes por carrera
     */
    @Query("SELECT s.career, COUNT(s) FROM Student s WHERE s.isActive = true GROUP BY s.career")
    List<Object[]> countByCareer();

    /**
     * Verifica si existe un estudiante con el código dado
     */
    boolean existsByStudentCode(String studentCode);

    /**
     * Busca estudiantes con encoding facial
     */
    @Query("SELECT s FROM Student s WHERE s.faceEncoding IS NOT NULL AND s.isActive = true")
    List<Student> findWithFaceEncoding();
}
