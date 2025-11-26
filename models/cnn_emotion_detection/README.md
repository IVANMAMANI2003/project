# Modelo CNN de Detección de Emociones Faciales con ResNet50

Este módulo implementa un modelo de reconocimiento de emociones faciales usando una arquitectura CNN basada en ResNet50 preentrenada en ImageNet.

## 📋 Características

- ✅ **ResNet50 Preentrenada**: Usa ResNet50 como backbone para transfer learning
- ✅ **Detección Facial con MTCNN**: Detecta y alinea caras automáticamente
- ✅ **Data Augmentation**: Rotación, flip horizontal, brillo, zoom
- ✅ **Entrenamiento en Dos Fases**: Primero solo clasificador, luego fine-tuning
- ✅ **Métricas Completas**: Accuracy, F1-score por emoción, matriz de confusión
- ✅ **Prueba con Cámara**: Script para probar el modelo en tiempo real

## 🚀 Instalación

### 1. Instalar Dependencias

```bash
pip install -r models/cnn_emotion_detection/requirements.txt
```

### 2. Verificar Dataset

Asegúrate de que el dataset esté en `data-entrenamiento/dataset-emotions/` con las siguientes carpetas:
- `Angry/`
- `Happy/`
- `Neutral/`
- `Sad/`
- `Surprise/`
- `Ahegao/` (o cualquier otra emoción)

Cada carpeta debe contener imágenes (.jpg, .png, .jpeg) de esa emoción.

## 🎓 Entrenamiento

### Entrenar el Modelo

```bash
python models/cnn_emotion_detection/train_resnet50_emotion.py
```

El script:
1. Carga las imágenes desde las carpetas
2. Detecta y alinea caras usando MTCNN
3. Redimensiona a 183x183 y normaliza
4. Aplica data augmentation
5. Divide el dataset en train/val/test (70/15/15)
6. Entrena el modelo en dos fases:
   - **Fase 1**: Solo clasificador (ResNet50 congelada)
   - **Fase 2**: Fine-tuning (últimas capas de ResNet50)
7. Evalúa y guarda métricas

### Resultados

Después del entrenamiento, se generan:
- `emotion_model_resnet50.h5` - Modelo entrenado
- `model_info.json` - Información del modelo (clases, métricas)
- `confusion_matrix.png` - Matriz de confusión
- `training_history.png` - Gráficas de entrenamiento

## 📷 Prueba con Cámara

### Probar el Modelo en Tiempo Real

```bash
python models/cnn_emotion_detection/test_resnet50_camera.py
```

**Controles:**
- `q` - Salir
- `s` - Guardar captura

El script muestra:
- Rectángulo verde alrededor de la cara detectada
- Emoción dominante con confianza
- Todas las emociones con sus probabilidades

## 💻 Uso en Código

### Ejemplo Básico

```python
from models.cnn_emotion_detection import ResNet50EmotionModel
import cv2

# Inicializar modelo
model = ResNet50EmotionModel()

# Leer imagen
image = cv2.imread("ruta/a/imagen.jpg")

# Detectar emociones
results = model.detect_emotions_in_frame(image)

# Procesar resultados
for result in results:
    print(f"Emoción: {result['dominant_emotion']}")
    print(f"Confianza: {result['confidence']:.2f}")
    print(f"Todas las emociones: {result['all_emotions']}")
```

### Ejemplo con Cámara

```python
from models.cnn_emotion_detection import ResNet50EmotionModel
import cv2

model = ResNet50EmotionModel()
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # Detectar emociones
    results = model.detect_emotions_in_frame(frame)
    
    # Dibujar resultados
    for result in results:
        x, y, w, h = result['face_box']
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        cv2.putText(frame, 
                   f"{result['dominant_emotion']}: {result['confidence']:.2f}",
                   (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    cv2.imshow('Emotion Detection', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
```

## 📊 Estructura del Modelo

```
Input (183, 183, 3)
    ↓
ResNet50 (preentrenada, congelada inicialmente)
    ↓
Global Average Pooling
    ↓
Dropout (0.5)
    ↓
Dense (512, ReLU)
    ↓
Dropout (0.5)
    ↓
Dense (256, ReLU)
    ↓
Dropout (0.3)
    ↓
Dense (6, Softmax) → 6 emociones
```

## ⚙️ Configuración

Puedes modificar los parámetros en `train_resnet50_emotion.py`:

```python
IMAGE_SIZE = (183, 183)      # Tamaño de imagen
BATCH_SIZE = 32              # Tamaño de batch
EPOCHS_INITIAL = 10          # Épocas fase 1
EPOCHS_FULL = 20             # Épocas fase 2
LEARNING_RATE = 0.001        # Learning rate inicial
VALIDATION_SPLIT = 0.15       # Porcentaje validación
TEST_SPLIT = 0.15             # Porcentaje test
```

## 🔧 Solución de Problemas

### Error: "Modelo no encontrado"
- Asegúrate de haber entrenado el modelo primero
- Verifica que `emotion_model_resnet50.h5` existe en `models/cnn_emotion_detection/`

### Error: "MTCNN no está instalado"
```bash
pip install mtcnn
```

### Error: "TensorFlow no está instalado"
```bash
pip install tensorflow
```

### GPU no detectada
- El modelo funciona en CPU, pero será más lento
- Para usar GPU, instala TensorFlow con soporte GPU:
  ```bash
  pip install tensorflow-gpu
  ```

### Memoria insuficiente
- Reduce `BATCH_SIZE` en el script de entrenamiento
- Reduce `IMAGE_SIZE` (aunque puede afectar la precisión)

## 📈 Mejoras Futuras

- [ ] Soporte para más emociones
- [ ] Modelo más ligero (MobileNet)
- [ ] Optimización con TensorFlow Lite
- [ ] API REST para inferencia
- [ ] Integración con el sistema principal

## 📝 Notas

- El modelo requiere imágenes de caras detectadas y alineadas
- MTCNN se usa para detección facial automática
- El tamaño de imagen 183x183 es un compromiso entre precisión y velocidad
- El entrenamiento puede tardar varias horas dependiendo del hardware

## 👥 Autor

Sistema de Visión Computacional - UPeU

