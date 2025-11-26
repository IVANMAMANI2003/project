# Sistema de Asistencia Universitaria - Backend

## Tecnologías
- **Spring Boot 3.3 LTS**
- **Java 21**
- **PostgreSQL**
- **JPA/Hibernate**
- **Spring Security**
- **OpenAPI/Swagger**

## Estructura del Proyecto
```
backend/
├── src/main/java/com/upeu/attendance/
│   ├── AttendanceApplication.java
│   ├── config/
│   ├── controller/
│   ├── service/
│   ├── repository/
│   ├── entity/
│   ├── dto/
│   └── integration/
├── src/main/resources/
│   ├── application.yml
│   └── data.sql
└── pom.xml
```

## Funcionalidades
- ✅ Gestión de estudiantes por ciclos
- ✅ Registro de asistencias (manual y facial)
- ✅ Integración con sistema Python de reconocimiento
- ✅ API REST completa
- ✅ Autenticación y autorización
- ✅ Documentación automática con Swagger

## Instalación
```bash
cd backend
mvn clean install
mvn spring-boot:run
```

## API Endpoints
- `GET /api/students` - Listar estudiantes
- `POST /api/students` - Crear estudiante
- `POST /api/attendance/facial` - Tomar asistencia por cámara
- `POST /api/attendance/manual` - Tomar asistencia manual
- `GET /api/reports` - Generar reportes
