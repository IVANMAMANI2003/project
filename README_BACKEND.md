# ⚙️ Manual de Usuario - Backend (Spring Boot)

Este manual describe el backend del sistema de asistencia y reconocimiento de emociones desarrollado en Spring Boot.

## 📋 Tabla de Contenidos

1. [Introducción](#introducción)
2. [Instalación y Configuración](#instalación-y-configuración)
3. [Estructura del Proyecto](#estructura-del-proyecto)
4. [API Endpoints](#api-endpoints)
5. [Integración con Python API](#integración-con-python-api)
6. [Base de Datos](#base-de-datos)
7. [Configuración](#configuración)
8. [Despliegue](#despliegue)
9. [Solución de Problemas](#solución-de-problemas)

---

## 🚀 Introducción

El backend es una aplicación Spring Boot que actúa como intermediario entre el frontend Angular y los servicios de Python, proporcionando:

- API REST para gestión de estudiantes
- API REST para control de asistencia
- API REST para detección de emociones
- Integración con servicios de Python (IA)
- Gestión de base de datos PostgreSQL
- Swagger UI para documentación de API

**Tecnologías utilizadas:**
- Spring Boot 3.x
- Spring Data JPA
- PostgreSQL
- Swagger/OpenAPI 3
- Maven

---

## ⚙️ Instalación y Configuración

### **Prerrequisitos**

- Java 21+
- Maven 3.8+
- PostgreSQL 13+
- Python 3.10+ (para servicios de IA)

### **Instalación**

```bash
# Navegar al directorio backend
cd backend

# Compilar proyecto
mvn clean install

# Ejecutar aplicación
mvn spring-boot:run
```

### **Configuración de Base de Datos**

1. **Crear base de datos PostgreSQL:**
   ```sql
   CREATE DATABASE attendance_system;
   ```

2. **Configurar aplicación:**
   Editar `src/main/resources/application.properties`:
   ```properties
   spring.datasource.url=jdbc:postgresql://localhost:5432/attendance_system
   spring.datasource.username=postgres
   spring.datasource.password=tu_password
   ```

3. **Las tablas se crean automáticamente** al iniciar la aplicación.

### **Configuración de Python API**

El backend se conecta a la API Python en `http://localhost:5000` por defecto.

Configurar en `application.properties`:
```properties
python.service.url=http://localhost:5000
```

---

## 📁 Estructura del Proyecto

```
backend/
├── src/
│   ├── main/
│   │   ├── java/com/upeu/attendance/
│   │   │   ├── controller/          # Controladores REST
│   │   │   │   ├── StudentController.java
│   │   │   │   ├── AttendanceController.java
│   │   │   │   ├── FacialEmotionController.java
│   │   │   │   ├── CnnFaceController.java
│   │   │   │   ├── VoiceRecognitionController.java
│   │   │   │   └── ConversationController.java
│   │   │   ├── service/             # Lógica de negocio
│   │   │   │   ├── StudentService.java
│   │   │   │   ├── AttendanceService.java
│   │   │   │   ├── FacialEmotionService.java
│   │   │   │   ├── CnnFaceService.java
│   │   │   │   └── ConversationService.java
│   │   │   ├── repository/          # Repositorios JPA
│   │   │   │   ├── StudentRepository.java
│   │   │   │   ├── AttendanceRepository.java
│   │   │   │   └── ...
│   │   │   ├── entity/              # Entidades JPA
│   │   │   │   ├── Student.java
│   │   │   │   ├── Attendance.java
│   │   │   │   └── ...
│   │   │   ├── dto/                 # Data Transfer Objects
│   │   │   │   ├── StudentDTO.java
│   │   │   │   └── ...
│   │   │   └── integration/        # Integración con Python
│   │   │       └── PythonIntegrationService.java
│   │   └── resources/
│   │       └── application.properties
│   └── test/                        # Tests
└── pom.xml                          # Dependencias Maven
```

---

## 🌐 API Endpoints

### **Swagger UI**

Acceder a la documentación interactiva:
```
http://localhost:8080/api/swagger-ui.html
```

### **Endpoints Principales**

#### **1. Estudiantes**

**GET** `/api/students`
- Obtener lista de estudiantes
- Query params: `page`, `size`, `search`

**GET** `/api/students/{id}`
- Obtener estudiante por ID

**POST** `/api/students`
- Crear nuevo estudiante
- Body: `StudentDTO`

**PUT** `/api/students/{id}`
- Actualizar estudiante

**DELETE** `/api/students/{id}`
- Eliminar estudiante

#### **2. Asistencias**

**GET** `/api/attendances`
- Obtener lista de asistencias
- Query params: `studentId`, `date`, `limit`, `offset`

**POST** `/api/attendances`
- Registrar nueva asistencia
- Body: `AttendanceDTO`

**GET** `/api/attendances/{id}`
- Obtener asistencia por ID

#### **3. Asistencia Facial**

**POST** `/api/facial-attendance/take`
- Tomar asistencia mediante reconocimiento facial
- Body: `{ "image_base64": "...", "student_id": "..." }`
- Retorna: Información del estudiante reconocido + emoción detectada

#### **4. Emociones Faciales (Modelo Clásico)**

**POST** `/api/facial-emotions/detect`
- Detectar emociones faciales
- Body: `{ "image_base64": "...", "student_id": "...", "notes": "..." }`
- Retorna: Emoción detectada + confianza + todas las emociones

**GET** `/api/facial-emotions`
- Obtener historial de emociones
- Query params: `studentId`, `limit`, `offset`

**GET** `/api/facial-emotions/{id}`
- Obtener emoción por ID

#### **5. CNN Face Recognition**

**POST** `/api/cnn-face/detect`
- Detectar emociones con modelo CNN ResNet50
- Body: `{ "image_base64": "...", "student_id": "...", "notes": "..." }`
- Retorna: Emoción detectada + confianza + todas las emociones + face_box

**GET** `/api/cnn-face`
- Obtener historial de detecciones CNN
- Query params: `studentId`, `limit`, `offset`

**GET** `/api/cnn-face/{id}`
- Obtener detección CNN por ID

#### **6. Reconocimiento de Voz**

**POST** `/api/voice/analyze`
- Analizar voz (transcripción + emociones)
- Body: `{ "audio_base64": "...", "student_id": "..." }`
- Retorna: Texto + emoción + VAD + sentimiento + todas las emociones

**POST** `/api/voice/generate-question`
- Generar pregunta adaptativa del bot
- Body: `{ "text": "...", "emotion": "...", "valence": ..., "arousal": ..., "dominance": ... }`
- Retorna: Pregunta generada por Ollama

#### **7. Conversaciones**

**GET** `/api/conversations`
- Obtener conversaciones
- Query params: `studentId`, `limit`, `offset`

**GET** `/api/conversations/{id}`
- Obtener conversación por ID con todos sus turnos

**POST** `/api/conversations`
- Crear nueva conversación

---

## 🔗 Integración con Python API

### **PythonIntegrationService**

El servicio `PythonIntegrationService` maneja todas las comunicaciones con la API Python.

**Configuración:**
```properties
python.service.url=http://localhost:5000
```

**Métodos principales:**
- `recognizeFace()` - Reconocimiento facial
- `detectFacialEmotions()` - Emociones faciales (modelo clásico)
- `detectCnnEmotions()` - Emociones CNN ResNet50
- `analyzeVoice()` - Análisis de voz
- `generateAdaptiveQuestion()` - Generar pregunta del bot
- `isPythonServiceAvailable()` - Verificar disponibilidad

### **Flujo de Integración**

1. Frontend → Backend (Spring Boot)
2. Backend → Python API (Flask)
3. Python API → Modelos de IA
4. Python API → Backend (respuesta)
5. Backend → Frontend (respuesta final)

### **Manejo de Errores**

El backend maneja errores de la API Python:
- Si Python API no está disponible → Retorna error 503
- Si hay error en el modelo → Retorna error 500
- Si la imagen/audio es inválido → Retorna error 400

---

## 🗄️ Base de Datos

### **Tablas Principales**

1. **students**
   - Información de estudiantes
   - Campos: id, student_code, first_name, last_name, email, phone, career, etc.

2. **attendances**
   - Registros de asistencia
   - Campos: id, student_id, class_session_id, attendance_time, emotion_detected, etc.

3. **facial_emotion_records**
   - Emociones detectadas (modelo clásico)
   - Campos: id, student_id, emotion_detected, confidence_score, all_emotions, etc.

4. **cnn_emotion_records**
   - Emociones detectadas (CNN ResNet50)
   - Campos: id, student_id, emotion_detected, confidence_score, model_version, etc.

5. **conversations**
   - Conversaciones con el bot
   - Campos: id, student_id, total_turns, summary, is_active, etc.

6. **conversation_turns**
   - Turnos individuales de conversación
   - Campos: id, conversation_id, user_text, user_emotion, bot_question, etc.

### **Relaciones**

- `Student` → `Attendance` (1:N)
- `Student` → `FacialEmotionRecord` (1:N)
- `Student` → `CnnEmotionRecord` (1:N)
- `Student` → `Conversation` (1:N)
- `Conversation` → `ConversationTurn` (1:N)

### **Migraciones**

Las tablas se crean automáticamente usando JPA/Hibernate al iniciar la aplicación.

---

## ⚙️ Configuración

### **application.properties**

```properties
# Servidor
server.port=8080

# Base de datos
spring.datasource.url=jdbc:postgresql://localhost:5432/attendance_system
spring.datasource.username=postgres
spring.datasource.password=tu_password
spring.datasource.driver-class-name=org.postgresql.Driver

# JPA
spring.jpa.hibernate.ddl-auto=update
spring.jpa.show-sql=false
spring.jpa.properties.hibernate.dialect=org.hibernate.dialect.PostgreSQLDialect

# Python API
python.service.url=http://localhost:5000

# CORS
spring.web.cors.allowed-origins=http://localhost:4200,http://127.0.0.1:4200
```

### **Variables de Entorno**

Puedes usar variables de entorno:
```bash
export SPRING_DATASOURCE_PASSWORD=tu_password
export PYTHON_SERVICE_URL=http://localhost:5000
```

---

## 🚀 Despliegue

### **Desarrollo**

```bash
mvn spring-boot:run
```

### **Producción**

1. **Compilar JAR:**
   ```bash
   mvn clean package
   ```

2. **Ejecutar JAR:**
   ```bash
   java -jar target/attendance-system-1.0.0.jar
   ```

3. **Con variables de entorno:**
   ```bash
   java -jar -Dspring.profiles.active=prod \
            -Dspring.datasource.password=prod_password \
            target/attendance-system-1.0.0.jar
   ```

### **Docker (Opcional)**

```dockerfile
FROM openjdk:21-jdk-slim
COPY target/attendance-system-1.0.0.jar app.jar
ENTRYPOINT ["java","-jar","/app.jar"]
```

```bash
docker build -t attendance-backend .
docker run -p 8080:8080 attendance-backend
```

---

## 🔧 Solución de Problemas

### **Error: "No se puede conectar a la base de datos"**

**Solución:**
- Verificar que PostgreSQL esté corriendo
- Verificar credenciales en `application.properties`
- Verificar que la base de datos exista

### **Error: "Python API no disponible"**

**Solución:**
- Verificar que la API Python esté corriendo en `http://localhost:5000`
- Verificar URL en `application.properties`
- Verificar logs de Python API

### **Error: "CORS"**

**Solución:**
- Verificar configuración CORS en controladores
- Asegurarse de que el frontend esté en la lista de orígenes permitidos

### **Error: "Tabla no existe"**

**Solución:**
- Verificar que `spring.jpa.hibernate.ddl-auto=update` esté configurado
- Reiniciar la aplicación para crear tablas

### **Error: "Puerto 8080 en uso"**

**Solución:**
- Cambiar puerto en `application.properties`: `server.port=8081`
- O cerrar la aplicación que está usando el puerto

### **Error de compilación Maven**

**Solución:**
```bash
# Limpiar y reinstalar
mvn clean install -U

# Verificar Java version
java -version  # Debe ser 21+
```

---

## 📊 Monitoreo y Logs

### **Logs**

Los logs se guardan en:
- Consola (desarrollo)
- Archivo `logs/application.log` (producción)

### **Niveles de Log**

Configurar en `application.properties`:
```properties
logging.level.root=INFO
logging.level.com.upeu.attendance=DEBUG
```

### **Health Check**

Endpoint de salud:
```
GET /actuator/health
```

---

## 🔐 Seguridad

### **Consideraciones Actuales**

- CORS configurado para desarrollo
- Validación de datos en DTOs
- Manejo de errores seguro

### **Recomendaciones para Producción**

1. **Autenticación:**
   - Implementar Spring Security
   - JWT tokens
   - Roles y permisos

2. **HTTPS:**
   - Configurar SSL/TLS
   - Certificados válidos

3. **Validación:**
   - Validar todos los inputs
   - Sanitizar datos

4. **Rate Limiting:**
   - Limitar peticiones por IP
   - Prevenir abuso

---

## 📝 Notas Importantes

1. **Primera ejecución:** Las tablas se crean automáticamente
2. **Python API requerida:** Para funciones de IA
3. **PostgreSQL requerida:** Base de datos principal
4. **Puerto 8080:** Por defecto, cambiar si es necesario
5. **CORS:** Configurado para desarrollo local

---

## 🔗 Referencias

- [Spring Boot Documentation](https://spring.io/projects/spring-boot)
- [Spring Data JPA](https://spring.io/projects/spring-data-jpa)
- [PostgreSQL](https://www.postgresql.org/docs/)
- [Swagger/OpenAPI](https://swagger.io/)

---

## 📞 Soporte

Para problemas o consultas:
- Revisar logs en `logs/application.log`
- Verificar Swagger UI: `http://localhost:8080/api/swagger-ui.html`
- Revisar documentación de Spring Boot

---

**Última actualización:** 2024
**Versión:** 1.0.0
**Framework:** Spring Boot 3.x
**Java:** 21+

