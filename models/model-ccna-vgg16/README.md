# 🧠 CNN-VGG16 Emotion Recognition Model

> **Modelo de reconocimiento de emociones integrado al sistema de asistencia**

## 📋 Descripción

Este módulo contiene el modelo CNN-VGG16 para reconocimiento de emociones faciales, adaptado del proyecto `/entrenar` para integrarse con el sistema de asistencia completo.

### 🎯 Características

- ✅ **Modelo CNN personalizado** y **VGG16** soportados
- ✅ **7 emociones**: angry, disgust, fear, happy, neutral, sad, surprise
- ✅ **Detección automática de rostros** con OpenCV
- ✅ **Integración completa** con frontend → backend → python_api
- ✅ **Soporte GPU/CPU** automático
- ✅ **Predicciones en tiempo real**

## 🏗️ Arquitectura

### 📁 Estructura del Módulo

```
models/model-ccna-vgg16/
├── __init__.py                 # Inicialización del módulo
├── emotion_cnn.py              # Definición de modelos CNN
├── emotion_predictor.py        # Predictor principal
├── data_processor.py           # Procesamiento de datos
├── best_emotion_model.pth      # Modelo entrenado
├── requirements.txt            # Dependencias
└── README.md                   # Esta documentación
```

### 🧠 Modelos Disponibles

#### 1. **CNN Personalizada** (por defecto)
```
INPUT: [1, 48, 48] ← Escala de grises
    ↓
CONV1: [32 filtros 3x3] + ReLU + MaxPool
CONV2: [64 filtros 3x3] + ReLU + MaxPool  
CONV3: [128 filtros 3x3] + ReLU + MaxPool
    ↓
FC1: [512 neuronas] + ReLU + Dropout
FC2: [7 neuronas] + Softmax
    ↓
OUTPUT: [7 probabilidades de emociones]
```

#### 2. **VGG16 Adaptado**
- VGG16 preentrenado modificado para 1 canal (escala de grises)
- Clasificador personalizado para 7 emociones
- Mayor precisión pero más recursos

## 🚀 Uso del Modelo

### 📥 Importación

```python
from models.model_ccna_vgg16 import EmotionPredictor

# Inicializar predictor
predictor = EmotionPredictor(
    model_path='models/model-ccna-vgg16/best_emotion_model.pth',
    model_type='custom',  # o 'vgg16'
    device='auto'  # auto, cpu, cuda
)
```

### 🔮 Predicción Simple

```python
# Desde archivo
result = predictor.predict_from_file('imagen.jpg')

# Desde base64
result = predictor.predict_from_base64(base64_data)

# Desde PIL Image
from PIL import Image
image = Image.open('imagen.jpg')
result = predictor.predict_emotion(image)
```

### 📊 Resultado de Predicción

```python
{
    'success': True,
    'faces_detected': 1,
    'predictions': [{
        'predicted_emotion': 'happy',
        'confidence': 0.85,
        'emoji': '😊',
        'face_id': 0,
        'bbox': (x, y, w, h),
        'probabilities': {
            'angry': 0.02,
            'disgust': 0.01,
            'fear': 0.03,
            'happy': 0.85,
            'neutral': 0.05,
            'sad': 0.02,
            'surprise': 0.02
        }
    }],
    'model_info': {
        'type': 'custom',
        'device': 'cuda',
        'emotions': ['angry', 'disgust', ...]
    }
}
```

## 🔧 Integración con el Sistema

### 1. **Python API** (`python_api/app.py`)

```python
from models.model_ccna_vgg16 import EmotionPredictor

# Inicializar en la API
emotion_predictor = EmotionPredictor(
    model_path='models/model-ccna-vgg16/best_emotion_model.pth'
)

@app.route('/analyze_emotion', methods=['POST'])
def analyze_emotion():
    data = request.json
    image_base64 = data.get('image')
    
    result = emotion_predictor.predict_from_base64(image_base64)
    return jsonify(result)
```

### 2. **Backend Java** (Spring Boot)

```java
@RestController
@RequestMapping("/api/emotions")
public class EmotionController {
    
    @PostMapping("/analyze")
    public ResponseEntity<?> analyzeEmotion(@RequestBody EmotionRequest request) {
        // Llamar a Python API
        String result = restTemplate.postForObject(
            "http://localhost:5000/analyze_emotion", 
            request, 
            String.class
        );
        return ResponseEntity.ok(result);
    }
}
```

### 3. **Frontend Angular**

```typescript
@Injectable()
export class EmotionService {
    
    analyzeEmotion(imageBase64: string): Observable<any> {
        return this.http.post('/api/emotions/analyze', {
            image: imageBase64
        });
    }
}
```

## 📊 Dataset

### 🗂️ Estructura de Datos

```
data-entrenamiento/data-ccn-vgg16/
├── train/
│   ├── angry/      [3,995 imágenes]
│   ├── disgust/    [436 imágenes]
│   ├── fear/       [4,097 imágenes]
│   ├── happy/      [7,215 imágenes]
│   ├── neutral/    [4,965 imágenes]
│   ├── sad/        [4,830 imágenes]
│   └── surprise/   [3,171 imágenes]
├── test/
│   ├── angry/      [958 imágenes]
│   ├── disgust/    [111 imágenes]
│   ├── fear/       [1,024 imágenes]
│   ├── happy/      [1,774 imágenes]
│   ├── neutral/    [1,233 imágenes]
│   ├── sad/        [1,247 imágenes]
│   └── surprise/   [831 imágenes]
└── validation/     [Opcional]
```

### 📈 Estadísticas

- **Total**: 35,887 imágenes
- **Entrenamiento**: 28,709 imágenes (80%)
- **Prueba**: 7,178 imágenes (20%)
- **Resolución**: 48x48 píxeles
- **Formato**: Escala de grises

## ⚙️ Configuración

### 🔧 Requisitos del Sistema

- **Python**: 3.8+
- **PyTorch**: 2.0+
- **CUDA**: 11.8+ (opcional, para GPU)
- **RAM**: 4GB mínimo, 8GB recomendado
- **VRAM**: 2GB (para VGG16 en GPU)

### 📦 Instalación

```bash
# Instalar dependencias
pip install -r models/model-ccna-vgg16/requirements.txt

# Para GPU (opcional)
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

## 🎭 Emociones Soportadas

| Emoción | Emoji | Descripción | Precisión |
|---------|-------|-------------|-----------|
| **Happy** | 😊 | Alegría, satisfacción | ~78% |
| **Neutral** | 😐 | Sin emoción particular | ~72% |
| **Sad** | 😢 | Tristeza, melancolía | ~69% |
| **Angry** | 😠 | Ira, molestia | ~67% |
| **Surprise** | 😲 | Asombro, sorpresa | ~61% |
| **Fear** | 😨 | Miedo, ansiedad | ~52% |
| **Disgust** | 🤢 | Repulsión, asco | ~45% |

## 🔍 Troubleshooting

### ❌ Problemas Comunes

#### **Modelo no carga**
```bash
# Verificar ruta del modelo
ls models/model-ccna-vgg16/best_emotion_model.pth

# Verificar permisos
chmod 644 models/model-ccna-vgg16/best_emotion_model.pth
```

#### **Error de GPU**
```python
# Forzar CPU
predictor = EmotionPredictor(device='cpu')

# Verificar CUDA
import torch
print(torch.cuda.is_available())
```

#### **Error de dependencias**
```bash
# Reinstalar PyTorch
pip uninstall torch torchvision
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

## 📈 Rendimiento

### ⚡ Métricas de Rendimiento

- **Precisión Global**: 65.2%
- **Tiempo de Inferencia**: ~50ms por imagen
- **Throughput**: 20 imágenes/segundo
- **Memoria GPU**: ~2GB (VGG16), ~500MB (Custom)
- **Memoria RAM**: ~1GB

### 🎯 Casos de Uso Óptimos

- ✅ **Análisis de asistencia**: Detectar estado emocional de estudiantes
- ✅ **Monitoreo en tiempo real**: Cámara web continua
- ✅ **Análisis de imágenes**: Procesamiento por lotes
- ✅ **Integración API**: Servicio web escalable

## 🚀 Próximas Mejoras

- [ ] **Modelo más grande** para mayor precisión
- [ ] **Detección de múltiples rostros** simultáneos
- [ ] **Análisis de emociones mixtas**
- [ ] **Optimización para móviles**
- [ ] **Entrenamiento continuo**

---

*Desarrollado para el sistema de asistencia inteligente - CICLO 8 IA*
