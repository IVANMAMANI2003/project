# 🎨 Manual de Usuario - Frontend (Angular)

Este manual describe el frontend del sistema de asistencia y reconocimiento de emociones desarrollado en Angular.

## 📋 Tabla de Contenidos

1. [Introducción](#introducción)
2. [Instalación y Configuración](#instalación-y-configuración)
3. [Estructura del Proyecto](#estructura-del-proyecto)
4. [Componentes Principales](#componentes-principales)
5. [Servicios](#servicios)
6. [Navegación y Rutas](#navegación-y-rutas)
7. [Uso del Sistema](#uso-del-sistema)
8. [Solución de Problemas](#solución-de-problemas)

---

## 🚀 Introducción

El frontend es una aplicación Angular que proporciona una interfaz web moderna para:
- Registro y gestión de estudiantes
- Control de asistencia mediante reconocimiento facial
- Detección de emociones faciales y de voz
- Visualización de reportes y estadísticas
- Interacción con bot dinámico

**Tecnologías utilizadas:**
- Angular 17+ (Standalone Components)
- Angular Material
- RxJS
- TypeScript

---

## ⚙️ Instalación y Configuración

### **Prerrequisitos**

- Node.js 18+
- npm 9+ o yarn 1.22+

### **Instalación**

```bash
# Navegar al directorio frontend
cd frontend

# Instalar dependencias
npm install

# O con yarn
yarn install
```

### **Configuración**

El frontend se conecta automáticamente a:
- **Backend Spring Boot:** `http://localhost:8080/api`
- **Python API:** `http://localhost:5000` (manejado por el backend)

Si necesitas cambiar las URLs, edita los servicios en `src/app/services/`.

### **Ejecutar en Desarrollo**

```bash
# Iniciar servidor de desarrollo
npm start

# O
ng serve

# La aplicación estará disponible en: http://localhost:4200
```

### **Compilar para Producción**

```bash
# Compilar
npm run build

# Los archivos compilados estarán en: frontend/dist/
```

---

## 📁 Estructura del Proyecto

```
frontend/
├── src/
│   ├── app/
│   │   ├── dashboard/              # Dashboard principal
│   │   ├── students/               # Gestión de estudiantes
│   │   ├── student-registration/   # Registro de estudiantes
│   │   ├── attendance/             # Lista de asistencias
│   │   ├── facial-attendance/      # Asistencia por reconocimiento facial
│   │   ├── facial-emotion-recognition/  # Detección de emociones faciales
│   │   ├── cnn-face-recognition/   # Detección CNN ResNet50
│   │   ├── voice-recognition/      # Reconocimiento de voz y emociones
│   │   ├── reports/                # Reportes y estadísticas
│   │   ├── services/               # Servicios Angular
│   │   ├── app.component.ts        # Componente raíz
│   │   └── app.routes.ts           # Configuración de rutas
│   ├── assets/                     # Recursos estáticos
│   └── styles.css                  # Estilos globales
├── angular.json                    # Configuración de Angular
├── package.json                    # Dependencias
└── tsconfig.json                   # Configuración TypeScript
```

---

## 🧩 Componentes Principales

### **1. Dashboard**

**Ruta:** `/dashboard`

**Descripción:** Vista principal con estadísticas y resumen del sistema.

**Características:**
- Estadísticas de estudiantes
- Resumen de asistencias
- Gráficos de emociones detectadas
- Accesos rápidos a funciones principales

### **2. Gestión de Estudiantes**

**Ruta:** `/students`

**Descripción:** Lista y gestión de todos los estudiantes registrados.

**Funcionalidades:**
- Ver lista de estudiantes
- Buscar estudiantes
- Ver detalles de cada estudiante
- Editar información

### **3. Registro de Estudiantes**

**Ruta:** `/student-registration`

**Descripción:** Formulario para registrar nuevos estudiantes con fotos.

**Funcionalidades:**
- Formulario de datos personales
- Captura de fotos para reconocimiento facial
- Validación de datos
- Registro en base de datos

**Uso:**
1. Llenar formulario con datos del estudiante
2. Tomar o subir fotos del estudiante (mínimo 3)
3. Hacer clic en "Registrar Estudiante"
4. El sistema entrenará el modelo automáticamente

### **4. Asistencias**

**Ruta:** `/attendance`

**Descripción:** Lista histórica de todas las asistencias registradas.

**Funcionalidades:**
- Ver lista de asistencias
- Filtrar por estudiante, fecha, tipo
- Exportar reportes
- Ver detalles de cada asistencia

### **5. Asistencia Facial**

**Ruta:** `/facial-attendance`

**Descripción:** Tomar asistencia usando reconocimiento facial en tiempo real.

**Funcionalidades:**
- Iniciar/detener cámara web
- Reconocimiento automático de estudiantes
- Detección de emociones simultánea
- Registro automático en base de datos

**Uso:**
1. Hacer clic en "Iniciar Cámara"
2. Permitir acceso a la cámara web
3. El estudiante debe posicionarse frente a la cámara
4. Hacer clic en "Tomar Asistencia"
5. El sistema reconocerá al estudiante y registrará la asistencia

### **6. Reconocimiento de Emociones Faciales**

**Ruta:** `/facial-emotion-recognition`

**Descripción:** Detección de emociones faciales usando modelo clásico (HOG + Random Forest).

**Funcionalidades:**
- Cámara web en tiempo real
- Detección de emociones
- Visualización de todas las emociones con probabilidades
- Historial de detecciones

**Uso:**
1. Hacer clic en "Iniciar Cámara"
2. Hacer clic en "Detectar Emoción"
3. Ver resultados en tiempo real
4. Revisar historial en la pestaña "Historial"

### **7. CNN Face Recognition**

**Ruta:** `/cnn-face`

**Descripción:** Detección de emociones usando modelo CNN ResNet50 (mayor precisión).

**Funcionalidades:**
- Cámara web en tiempo real
- Detección con modelo deep learning
- Visualización de emociones con barras de probabilidad
- Historial completo

**Uso:**
1. Hacer clic en "Iniciar Cámara"
2. Hacer clic en "Detectar Emoción"
3. Ver resultados con mayor precisión
4. Revisar historial de detecciones

**Nota:** Requiere que el modelo ResNet50 esté entrenado.

### **8. Reconocimiento de Voz**

**Ruta:** `/voice-recognition`

**Descripción:** Análisis completo de voz: transcripción, emociones y sentimiento.

**Funcionalidades:**
- Grabación de audio
- Transcripción a texto (Whisper)
- Análisis de emociones en voz (VAD: Valence, Arousal, Dominance)
- Análisis de sentimiento en texto
- Generación de preguntas adaptativas (Bot)
- Visualización de todas las emociones detectadas

**Uso:**
1. Hacer clic en "Iniciar Grabación"
2. Hablar durante la grabación
3. Hacer clic en "Detener y Analizar"
4. Ver resultados:
   - Texto transcrito
   - Emoción de voz dominante
   - Dimensiones VAD
   - Todas las emociones con probabilidades
   - Sentimiento del texto
   - Pregunta adaptativa del bot

### **9. Reportes**

**Ruta:** `/reports`

**Descripción:** Generación de reportes y estadísticas del sistema.

**Funcionalidades:**
- Reportes de asistencia
- Estadísticas de emociones
- Gráficos y visualizaciones
- Exportación a PDF/Excel

---

## 🔌 Servicios

### **StudentService**

**Ubicación:** `src/app/services/student.service.ts`

**Funcionalidades:**
- Obtener lista de estudiantes
- Registrar nuevo estudiante
- Actualizar estudiante
- Eliminar estudiante

### **AttendanceService**

**Ubicación:** `src/app/services/attendance.service.ts`

**Funcionalidades:**
- Obtener asistencias
- Registrar asistencia
- Filtrar asistencias

### **FacialEmotionService**

**Ubicación:** `src/app/services/facial-emotion.service.ts`

**Funcionalidades:**
- Detectar emociones faciales (modelo clásico)
- Obtener historial de emociones

### **CnnFaceService**

**Ubicación:** `src/app/services/cnn-face.service.ts`

**Funcionalidades:**
- Detectar emociones con CNN ResNet50
- Obtener historial de detecciones CNN

### **VoiceRecognitionService**

**Ubicación:** `src/app/services/voice-recognition.service.ts`

**Funcionalidades:**
- Analizar voz (transcripción + emociones)
- Generar preguntas adaptativas
- Obtener historial de conversaciones

---

## 🗺️ Navegación y Rutas

### **Menú Lateral**

El menú lateral (hamburger menu) contiene:

- **Dashboard** - Vista principal
- **Estudiantes** - Lista de estudiantes
- **Registrar Estudiante** - Formulario de registro
- **Asistencias** - Lista de asistencias
- **Asistencia Facial** - Reconocimiento facial
- **Reconocimiento de Voz** - Análisis de voz
- **Rec. Emociones Faciales** - Emociones (modelo clásico)
- **CNN Face** - Emociones (CNN ResNet50)
- **Reportes** - Reportes y estadísticas

### **Rutas Configuradas**

```typescript
/dashboard                    → DashboardComponent
/students                     → StudentsComponent
/student-registration         → StudentRegistrationComponent
/attendance                   → AttendanceComponent
/facial-attendance           → FacialAttendanceComponent
/voice-recognition           → VoiceRecognitionComponent
/facial-emotion-recognition  → FacialEmotionRecognitionComponent
/cnn-face                    → CnnFaceRecognitionComponent
/reports                     → ReportsComponent
```

---

## 💻 Uso del Sistema

### **Flujo Típico de Registro de Estudiante**

1. Ir a "Registrar Estudiante"
2. Llenar formulario:
   - Código de estudiante
   - Nombres y apellidos
   - Email, teléfono
   - Carrera, semestre
3. Tomar o subir fotos (mínimo 3)
4. Hacer clic en "Registrar"
5. Esperar confirmación

### **Flujo de Toma de Asistencia**

1. Ir a "Asistencia Facial"
2. Hacer clic en "Iniciar Cámara"
3. El estudiante se posiciona frente a la cámara
4. Hacer clic en "Tomar Asistencia"
5. El sistema:
   - Detecta la cara
   - Reconoce al estudiante
   - Detecta la emoción
   - Registra la asistencia
6. Ver confirmación en pantalla

### **Flujo de Análisis de Voz**

1. Ir a "Reconocimiento de Voz"
2. Hacer clic en "Iniciar Grabación"
3. Hablar durante la grabación
4. Hacer clic en "Detener y Analizar"
5. Ver resultados:
   - Texto transcrito
   - Emoción detectada
   - Dimensiones VAD
   - Todas las emociones
   - Sentimiento del texto
   - Pregunta del bot

### **Flujo de Detección de Emociones (CNN)**

1. Ir a "CNN Face"
2. Hacer clic en "Iniciar Cámara"
3. Hacer clic en "Detectar Emoción"
4. Ver resultados con barras de probabilidad
5. Revisar historial en pestaña "Historial"

---

## 🔧 Solución de Problemas

### **Error: "No se puede conectar al backend"**

**Solución:**
- Verificar que el backend Spring Boot esté corriendo en `http://localhost:8080`
- Verificar CORS en el backend
- Revisar la consola del navegador para errores

### **Error: "Cámara no disponible"**

**Solución:**
- Verificar permisos de cámara en el navegador
- Asegurarse de que no haya otra aplicación usando la cámara
- Probar en otro navegador

### **Error: "Modelo no disponible" (CNN)**

**Solución:**
- Entrenar el modelo ResNet50:
  ```bash
  python models/cnn_emotion_detection/train_resnet50_emotion.py
  ```
- Verificar que el archivo `emotion_model_resnet50.h5` exista

### **Error: "Servicio no disponible" (Voz)**

**Solución:**
- Verificar que la API Python esté corriendo en `http://localhost:5000`
- Verificar que Ollama esté corriendo (para el bot)
- Revisar logs del backend

### **Error de compilación**

**Solución:**
```bash
# Limpiar cache
rm -rf node_modules .angular
npm install
npm start
```

### **Error: "CORS"**

**Solución:**
- Verificar que el backend tenga CORS configurado para `http://localhost:4200`
- Verificar configuración en `PythonIntegrationService.java`

---

## 📱 Responsive Design

El frontend es responsive y funciona en:
- **Desktop:** Pantallas grandes (1920x1080+)
- **Tablet:** Pantallas medianas (768px - 1024px)
- **Mobile:** Pantallas pequeñas (320px - 767px)

---

## 🎨 Temas y Personalización

El sistema usa Angular Material con tema personalizado:
- Color primario: Azul (#1976d2)
- Color de acento: Naranja
- Color de advertencia: Rojo

Para cambiar el tema, edita `styles.css` o configura Angular Material.

---

## 📊 Rendimiento

**Optimizaciones implementadas:**
- Lazy loading de componentes
- OnPush change detection
- Compresión de imágenes
- Caché de datos

**Recomendaciones:**
- Usar navegadores modernos (Chrome, Firefox, Edge)
- Tener buena conexión a internet
- Cerrar otras pestañas si hay problemas de rendimiento

---

## 🔐 Seguridad

**Consideraciones:**
- Las imágenes se envían como base64
- No se almacenan credenciales en el frontend
- Las peticiones usan HTTPS en producción
- Validación de datos en cliente y servidor

---

## 📝 Notas Importantes

1. **Primera carga:** Puede tardar si hay muchos datos
2. **Cámara web:** Requiere permisos del navegador
3. **Modelos grandes:** La primera descarga de modelos puede tardar
4. **Backend requerido:** El frontend necesita el backend corriendo
5. **Python API:** Requerida para análisis de voz y emociones

---

## 🔗 Referencias

- [Angular Documentation](https://angular.io/docs)
- [Angular Material](https://material.angular.io/)
- [RxJS](https://rxjs.dev/)

---

**Última actualización:** 2024
**Versión:** 1.0.0
**Framework:** Angular 17+

