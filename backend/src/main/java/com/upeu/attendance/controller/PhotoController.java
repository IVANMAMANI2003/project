package com.upeu.attendance.controller;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;

import org.springframework.core.io.Resource;
import org.springframework.core.io.UrlResource;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * Controlador para servir fotos de estudiantes
 */
@RestController
@RequestMapping("/api/photos")
@CrossOrigin(origins = {"http://localhost:4200", "http://127.0.0.1:4200"})
public class PhotoController {

    private static final String PHOTOS_DIR = System.getProperty("user.dir") + "/backend/src/main/resources/static/student-photos/";

    @GetMapping("/student/{studentId}")
    public ResponseEntity<Resource> getStudentPhoto(@PathVariable String studentId) {
        try {
            System.out.println("🔍 Buscando foto para estudiante: " + studentId);
            System.out.println("📁 Directorio de fotos: " + PHOTOS_DIR);
            
            // Buscar archivos de imagen para el estudiante
            Path photosDir = Paths.get(PHOTOS_DIR);
            System.out.println("📂 Directorio existe: " + Files.exists(photosDir));
            
            if (!Files.exists(photosDir)) {
                System.out.println("❌ Directorio no encontrado: " + photosDir);
                return ResponseEntity.notFound().build();
            }

            // Buscar archivos que empiecen con el studentId
            Resource resource = Files.walk(photosDir)
                    .filter(Files::isRegularFile)
                    .filter(path -> path.getFileName().toString().startsWith(studentId + "_"))
                    .filter(path -> {
                        String fileName = path.getFileName().toString().toLowerCase();
                        return fileName.endsWith(".jpg") || fileName.endsWith(".jpeg") || 
                               fileName.endsWith(".png") || fileName.endsWith(".gif");
                    })
                    .findFirst()
                    .map(path -> {
                        try {
                            return new UrlResource(path.toUri());
                        } catch (Exception e) {
                            return null;
                        }
                    })
                    .orElse(null);

            if (resource == null || !resource.exists()) {
                return ResponseEntity.notFound().build();
            }

            // Determinar el tipo de contenido
            String contentType = "application/octet-stream";
            try {
                contentType = Files.probeContentType(Paths.get(resource.getURI()));
                if (contentType == null) {
                    contentType = "application/octet-stream";
                }
            } catch (IOException e) {
                // Usar el tipo por defecto
            }

            return ResponseEntity.ok()
                    .contentType(MediaType.parseMediaType(contentType))
                    .header(HttpHeaders.CONTENT_DISPOSITION, "inline; filename=\"" + resource.getFilename() + "\"")
                    .body(resource);

        } catch (Exception e) {
            return ResponseEntity.internalServerError().build();
        }
    }

    @GetMapping("/student/{studentId}/default")
    public ResponseEntity<Resource> getDefaultStudentPhoto() {
        try {
            Path defaultPhoto = Paths.get("src/main/resources/static/default-student.png");
            if (!Files.exists(defaultPhoto)) {
                return ResponseEntity.notFound().build();
            }

            Resource resource = new UrlResource(defaultPhoto.toUri());
            return ResponseEntity.ok()
                    .contentType(MediaType.IMAGE_PNG)
                    .header(HttpHeaders.CONTENT_DISPOSITION, "inline; filename=\"default-student.png\"")
                    .body(resource);

        } catch (Exception e) {
            return ResponseEntity.internalServerError().build();
        }
    }
}
