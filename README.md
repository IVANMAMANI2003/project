# 🎓 Sistema de Asistencia Universitaria UPeU

Sistema completo de gestión de asistencias universitarias con reconocimiento facial y detección de emociones, desarrollado con **Spring Boot 3.3 LTS**, **Angular 19** y **Python**.

## 🏗️ Arquitectura del Sistema

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   Python API    │
│   Angular 19    │◄──►│   Spring Boot   │◄──►│   Flask         │
│                 │    │   Java 21       │    │   OpenCV        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Dashboard     │    │   PostgreSQL    │    │   Dataset LFW   │
│   Web UI        │    │   Database      │    │   Emotions      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🚀 Características Principales

### ✅ **Gestión de Estudiantes**
- Registro por ciclos de estudio
- Carga masiva desde dataset LFW
- Búsqueda y filtrado avanzado
- Gestión de perfiles y fotos

### ✅ **Asistencia Inteligente**
- **Reconocimiento Facial**: OpenCV + Template Matching
- **Detección de Emociones**: Modelo entrenado con dataset real
- **Asistencia Manual**: Para casos especiales
- **Tiempo Real**: Procesamiento instantáneo

### ✅ **Análisis Emocional**
- **Facial**: 6 emociones detectadas (Happy, Sad, Angry, Surprise, Neutral, Ahegao)
- **Voz**: Análisis avanzado con modelo Wav2Vec2 (audeering)
- **Dimensiones VAD**: Valence, Arousal, Dominance
- **Análisis de Texto**: Sentimiento y emoción del contenido transcrito
- Confianza de detección
- Estadísticas emocionales
- Reportes de bienestar estudiantil

### ✅ **Reconocimiento de Voz con IA**
- **Speech-to-Text**: Transcripción usando Whisper
- **Análisis de Tono**: Modelo avanzado Wav2Vec2 con dimensiones VAD
- **Análisis de Sentimiento**: Modelo pysentimiento para español
- **Bot Dinámico**: Generación adaptativa de preguntas con Ollama
- **Historial de Conversaciones**: Almacenamiento y visualización
- **Filtrado Avanzado**: Por emoción, sentimiento, fecha

### ✅ **Reportes Avanzados**
- Dashboard en tiempo real
- Estadísticas por ciclo y carrera
- Análisis de emociones
- Exportación PDF/CSV

## 🛠️ Tecnologías Utilizadas

### **Backend (Spring Boot 3.3 LTS)**
- **Java 21** - Lenguaje principal
- **Spring Boot 3.3.4** - Framework principal
- **Spring Security** - Autenticación y autorización
- **Spring Data JPA** - Persistencia de datos
- **PostgreSQL** - Base de datos principal
- **OpenAPI/Swagger** - Documentación automática

### **Frontend (Angular 19)**
- **Angular 19** - Framework frontend
- **Angular Material** - Componentes UI
- **TypeScript 5.4** - Lenguaje principal
- **RxJS** - Programación reactiva
- **Chart.js** - Gráficos y visualizaciones

### **Python API (Flask)**
- **Flask** - Framework web
- **OpenCV** - Procesamiento de imágenes
- **NumPy** - Computación numérica
- **Pandas** - Manipulación de datos
- **Scikit-learn** - Machine Learning
- **PostgreSQL** - Integración con base de datos
- **Whisper** - Speech-to-Text (OpenAI)
- **Wav2Vec2** - Análisis emocional de voz (audeering)
- **Transformers** - Modelos pre-entrenados
- **Librosa** - Procesamiento de audio
- **Ollama** - Generación de preguntas adaptativas

## 📁 Estructura del Proyecto

```
project/
├── backend/                          # Spring Boot Backend
│   ├── src/main/java/com/upeu/attendance/
│   │   ├── AttendanceApplication.java
│   │   ├── controller/               # Controladores REST
│   │   ├── service/                  # Lógica de negocio
│   │   ├── repository/               # Acceso a datos
│   │   ├── entity/                   # Entidades JPA
│   │   ├── dto/                      # DTOs
│   │   └── integration/              # Integración Python
│   ├── src/main/resources/
│   │   └── application.yml           # Configuración
│   └── pom.xml                       # Dependencias Maven
│
├── frontend/                         # Angular Frontend
│   ├── src/app/
│   │   ├── dashboard/                # Dashboard principal
│   │   ├── students/                 # Gestión estudiantes
│   │   ├── attendance/               # Gestión asistencias
│   │   ├── facial-attendance/        # Asistencia facial
│   │   ├── reports/                  # Reportes
│   │   ├── services/                 # Servicios HTTP
│   │   └── models/                   # Modelos TypeScript
│   ├── package.json                  # Dependencias NPM
│   └── angular.json                  # Configuración Angular
│
├── python_api/                       # API Python
│   ├── app.py                        # Aplicación Flask
│   └── requirements.txt              # Dependencias Python
│
├── models/                           # Modelos Python
│   ├── face_recognition.py           # Reconocimiento facial
│   ├── emotion_detection.py          # Detección emociones
│   ├── emotion_trainer.py            # Entrenamiento modelo
│   ├── voice_ai_module/              # Módulo de voz con IA
│   │   ├── stt_whisper.py           # Speech-to-Text (Whisper)
│   │   ├── ser_emotion_advanced.py  # Análisis emocional avanzado (Wav2Vec2)
│   │   ├── text_sentiment.py        # Análisis de sentimiento de texto
│   │   ├── fusion.py                # Fusión de resultados
│   │   └── recorder.py               # Grabación de audio
│   └── bot_dynamic/                  # Bot dinámico
│       ├── ollama_client.py         # Cliente Ollama
│       ├── bot.py                    # Lógica del bot
│       └── conversation_storage.py   # Almacenamiento conversaciones
│
├── database/                         # Base de datos
│   ├── models.py                     # Modelos SQLAlchemy (unificado)
│   └── database_manager.py           # Gestor de BD (crea todas las tablas)
│
├── setup_database_unified.py         # Script unificado de setup BD
│
├── data-entrenamiento/               # Datasets
│   ├── dataset-emotions/             # Dataset emociones
│   └── dataset-asistencia/           # Dataset LFW
│
└── README.md                         # Este archivo
```

## 🚀 Instalación y Configuración

### **1. Prerrequisitos**
```bash
# Java 21
java --version

# Node.js 18+
node --version

# Python 3.11+
python --version

# PostgreSQL 13+
psql --version

# Maven 3.8+
mvn --version
```

### **2. Configurar Base de Datos**

#### **Opción A: PostgreSQL (Recomendado para producción)**
```bash
# Crear base de datos PostgreSQL
createdb attendance_system

# Configurar usuario
psql -U postgres -c "CREATE USER postgres WITH PASSWORD '123456';"
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE attendance_system TO postgres;"
```

#### **Opción B: SQLite (Desarrollo rápido)**
```bash
# No requiere configuración adicional
# La base de datos se crea automáticamente en attendance_system.db
```

#### **Crear todas las tablas (Unificado)**
```bash
# Usar el script unificado que crea TODAS las tablas automáticamente
python setup_database_unified.py

# O simplemente inicializar DatabaseManager en Python
python -c "from database.database_manager import DatabaseManager; DatabaseManager()"
```

**Tablas creadas automáticamente:**
- `students` - Estudiantes
- `class_sessions` - Sesiones de clase
- `attendances` - Asistencias
- `emotion_records` - Registros de emociones
- `system_logs` - Logs del sistema
- `system_configurations` - Configuraciones
- `conversations` - Conversaciones con el bot
- `conversation_turns` - Turnos de conversación (con análisis completo)

### **3. Configurar Backend (Spring Boot)**
```bash
cd backend

# Instalar dependencias
mvn clean install

# Ejecutar aplicación
mvn spring-boot:run
```

**Backend disponible en:** `http://localhost:8080`
**Swagger UI:** `http://localhost:8080/api/swagger-ui.html`

### **4. Configurar Python API**
```bash
# Instalar dependencias Python
pip install -r python_api/requirements.txt
pip install -r models/voice_ai_module/requirements.txt
pip install -r models/bot_dynamic/requirements.txt

# Instalar Ollama (para el bot dinámico)
# Windows: https://ollama.com/download
# Linux/Mac: curl -fsSL https://ollama.com/install.sh | sh

# Iniciar Ollama
ollama serve

# Descargar modelo de Ollama
ollama pull deepseek-r1:8b

# Cargar dataset LFW (opcional)
python load_lfw_dataset.py

# Ejecutar API Python
python python_api/app.py
```

**Python API disponible en:** `http://localhost:5000`

**Nota:** Los modelos de IA (Whisper, Wav2Vec2, pysentimiento) se descargan automáticamente la primera vez que se usan.

### **5. Configurar Frontend (Angular)**
```bash
cd frontend

# Instalar dependencias
npm install

# Ejecutar aplicación
npm start
```

**Frontend disponible en:** `http://localhost:4200`

## 📊 Datasets y Modelos Utilizados

### **Dataset de Emociones (Facial)**
- **15,453 imágenes** de 6 emociones
- **Distribución:**
  - Happy: 3,740 imágenes
  - Neutral: 4,027 imágenes
  - Sad: 3,934 imágenes
  - Angry: 1,313 imágenes
  - Surprise: 1,234 imágenes
  - Ahegao: 1,205 imágenes

### **Dataset LFW (Labeled Faces in the Wild)**
- **5,750 personas** para reconocimiento facial
- **13,233 imágenes** totales
- Carga automática a base de datos PostgreSQL

### **Modelos de IA para Voz**
- **Whisper (OpenAI)**: Speech-to-Text multilingüe
- **Wav2Vec2 (audeering)**: Análisis emocional con dimensiones VAD
  - Modelo: `audeering/wav2vec2-large-robust-12-ft-emotion-msp-dim`
  - Salidas: Valence, Arousal, Dominance
- **pysentimiento/robertuito**: Análisis de sentimiento en español
- **Ollama (deepseek-r1:8b)**: Generación de preguntas adaptativas

## 🔧 API Endpoints

### **Estudiantes**
```http
GET    /api/students              # Listar estudiantes
POST   /api/students              # Crear estudiante
GET    /api/students/{id}         # Obtener estudiante
PUT    /api/students/{id}         # Actualizar estudiante
DELETE /api/students/{id}         # Eliminar estudiante
GET    /api/students/cycle/{cycle} # Estudiantes por ciclo
GET    /api/students/career/{career} # Estudiantes por carrera
```

### **Asistencias**
```http
POST   /api/attendance/facial     # Asistencia facial
POST   /api/attendance/manual     # Asistencia manual
GET    /api/attendance/student/{id} # Asistencias por estudiante
GET    /api/attendance/date-range # Asistencias por fecha
GET    /api/attendance/statistics # Estadísticas
```

### **Python API**
```http
GET    /health                    # Estado del servicio
POST   /recognize                 # Reconocimiento facial
POST   /emotions                  # Detección emociones
GET    /students                  # Sincronización estudiantes
POST   /analyze_voice             # Análisis completo de voz (STT + SER + Text)
POST   /generate_question         # Generar pregunta adaptativa del bot
```

### **Conversaciones**
```http
GET    /api/conversations         # Listar todas las conversaciones
GET    /api/conversations/{id}    # Obtener conversación específica
POST   /api/conversations          # Guardar nueva conversación
GET    /api/conversations/filter  # Filtrar conversaciones (emoción, sentimiento, fecha)
```

## 🎯 Funcionalidades Principales

### **1. Dashboard en Tiempo Real**
- Estadísticas de estudiantes
- Asistencias del día
- Estado del sistema
- Accesos rápidos

### **2. Gestión de Estudiantes**
- Registro por ciclos (1-10)
- Carreras universitarias
- Facultades
- Fotos de perfil
- Búsqueda avanzada

### **3. Asistencia Facial**
- Cámara web integrada
- Reconocimiento en tiempo real
- Detección de emociones
- Captura automática
- Validación de confianza

### **4. Reconocimiento de Voz con IA**
- **Grabación de audio** en tiempo real
- **Transcripción automática** con Whisper
- **Análisis emocional avanzado** con Wav2Vec2:
  - Emociones discretas (happy, sad, angry, neutral, fear, surprise, disgust)
  - Dimensiones VAD (Valence, Arousal, Dominance)
  - Probabilidades de todas las emociones
- **Análisis de sentimiento del texto**:
  - Sentimiento (positive, negative, neutral)
  - Emoción del contenido
  - Polaridad (-1.0 a 1.0)
- **Bot dinámico adaptativo**:
  - Generación de preguntas contextuales con Ollama
  - Adaptación según emoción y sentimiento detectados
  - Historial de conversaciones
- **Visualización completa**:
  - Todas las emociones con sus probabilidades
  - Dimensiones VAD
  - Análisis combinado de voz y texto

### **5. Reportes y Análisis**
- Estadísticas por ciclo
- Análisis emocional (facial y vocal)
- Tendencias de asistencia
- Análisis de conversaciones
- Exportación de datos
- Gráficos interactivos

## 🔒 Seguridad

- **Spring Security** para autenticación
- **CORS** configurado para frontend
- **Validación** de datos en backend
- **Sanitización** de entradas
- **Logs** de auditoría

## 📈 Monitoreo

- **Actuator** para métricas
- **Health checks** automáticos
- **Logs** estructurados
- **Métricas** de rendimiento

## 🗄️ Base de Datos Unificada

El sistema ahora usa un **gestor unificado de base de datos** (`database_manager.py`) que crea automáticamente todas las tablas necesarias, eliminando la necesidad de ejecutar scripts SQL manualmente.

### **Ventajas:**
- ✅ **Un solo punto de creación**: Todo se maneja desde `database_manager.py`
- ✅ **Portable**: Funciona en cualquier PC sin scripts SQL adicionales
- ✅ **Automático**: Las tablas se crean al inicializar el gestor
- ✅ **Completo**: Incluye todas las tablas (estudiantes, asistencias, conversaciones, etc.)

### **Uso:**
```python
from database.database_manager import DatabaseManager

# Esto crea TODAS las tablas automáticamente
db_manager = DatabaseManager()
```

### **Script de Setup:**
```bash
# Crear todas las tablas de una vez
python setup_database_unified.py
```

## 🔧 Solución de Problemas

### **Error de DLL de PyTorch (Windows)**
Si encuentras el error `[WinError 1114] Error loading "c10.dll"`:

**Solución 1: Reinstalar PyTorch (CPU-only)**
```bash
# Desinstalar PyTorch actual
pip uninstall torch torchvision torchaudio

# Reinstalar versión CPU-only (más estable en Windows)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

**Solución 2: Instalar Visual C++ Redistributables**
1. Descargar e instalar: https://aka.ms/vs/17/release/vc_redist.x64.exe
2. Reiniciar el sistema
3. Reintentar la ejecución

**Solución 3: Verificar conflictos de versiones**
```bash
# Ejecutar diagnóstico
python diagnose_environment.py

# Reinstalar todas las dependencias
pip install --upgrade -r requirements.txt -r python_api/requirements.txt -r models/voice_ai_module/requirements.txt
```

### **Error: `ImportError: cannot import name 'ComplexWarning' from 'numpy.core.numeric'`**
Este error ocurre cuando hay incompatibilidad entre numpy y scikit-learn.

**Solución:**
```bash
# Actualizar scikit-learn a versión compatible
pip install --upgrade scikit-learn>=1.3.0

# O reinstalar todas las dependencias
pip install --upgrade -r requirements.txt -r python_api/requirements.txt
```

### **Conflictos de Dependencias (protobuf, opencv-contrib-python)**
Si ves errores como:
- `mediapipe requires protobuf<5,>=4.25.3, but you have protobuf 4.21.12`
- `opencv-contrib-python requires numpy<2.3.0,>=2, but you have numpy 1.26.4`

**Solución Automática:**
```bash
# Ejecutar el script de corrección automática
python fix_dependencies.py
```

**Solución Manual:**
```bash
# 1. Desinstalar opencv-contrib-python (conflicto con opencv-python)
pip uninstall opencv-contrib-python

# 2. Actualizar protobuf
pip install --upgrade "protobuf>=4.25.3,<5.0.0"

# 3. Reinstalar dependencias
pip install --upgrade -r requirements.txt -r python_api/requirements.txt
```

### **Error: `No module named 'models.voice_ai_module.ser_emotion'`**
Este error ocurre si se renombró o eliminó el archivo `ser_emotion.py`.

**Solución:**
- Verificar que `models/voice_ai_module/__init__.py` no importe módulos eliminados
- El sistema ahora usa `ser_emotion_advanced.py` exclusivamente

### **Diagnóstico Completo del Entorno**
Ejecuta el script de diagnóstico para verificar todas las dependencias:
```bash
python diagnose_environment.py
```

Este script verificará:
- ✅ Versiones de Python, NumPy, scikit-learn
- ✅ PyTorch y detección de problemas de DLL
- ✅ transformers, OpenCV, librosa
- ✅ Compatibilidad entre paquetes

## 🚀 Despliegue

### **Docker (Recomendado)**
```bash
# Construir imágenes
docker-compose build

# Ejecutar servicios
docker-compose up -d
```

### **Producción**
```bash
# Backend
mvn clean package
java -jar target/attendance-system-1.0.0.jar

# Frontend
npm run build
# Servir archivos estáticos

# Python API
gunicorn -w 4 -b 0.0.0.0:5000 python_api.app:app

# Ollama (requerido para el bot)
ollama serve
```

## 🔄 Migración desde Scripts SQL

Si ya tenías las tablas creadas con scripts SQL, el sistema es **compatible hacia atrás**. El `database_manager.py` detectará tablas existentes y solo creará las que falten.

Para migrar completamente:
1. Ejecuta `python setup_database_unified.py`
2. El sistema verificará y creará solo las tablas faltantes
3. No se perderán datos existentes

## 🤝 Contribución

1. Fork el proyecto
2. Crear rama feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit cambios (`git commit -am 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crear Pull Request

## 📝 Licencia

Este proyecto está bajo la Licencia MIT. Ver `LICENSE` para más detalles.

## 👥 Autores

- **Sistema UPeU** - Desarrollo completo
- **Universidad Peruana Unión** - Requerimientos y validación

## 📞 Soporte

Para soporte técnico o consultas:
- **Email:** soporte@upeu.edu.pe
- **Documentación:** [Wiki del Proyecto](https://github.com/upeu/attendance-system/wiki)
- **Issues:** [GitHub Issues](https://github.com/upeu/attendance-system/issues)

---

## 🎉 ¡Sistema Listo para Usar!

El sistema está completamente configurado y listo para ser utilizado en un entorno universitario real. Combina las mejores tecnologías modernas para ofrecer una solución robusta, escalable y fácil de usar.

**¡Bienvenido al futuro de la gestión de asistencias universitarias!** 🚀



Instalar dependencias:
pip install -r models/cnn_emotion_detection/requirements.txt

Entrenar el modelo:
python models/cnn_emotion_detection/train_resnet50_emotion.py
Probar con cámara:
python models/cnn_emotion_detection/test_resnet50_camera.py




npm install @swimlane/ngx-charts



npm install --save-dev @types/d3-shape @types/d3-scale @types/d3-selection