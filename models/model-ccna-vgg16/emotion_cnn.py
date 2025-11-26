"""
Modelo CNN para reconocimiento de emociones
Adaptado del proyecto /entrenar con soporte para VGG16
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import models
import numpy as np

class EmotionCNN(nn.Module):
    """
    Red Neuronal Convolucional para clasificación de emociones
    Soporta tanto arquitectura personalizada como VGG16
    """
    
    def __init__(self, num_classes=7, model_type='custom', pretrained=True):
        super(EmotionCNN, self).__init__()
        
        self.num_classes = num_classes
        self.model_type = model_type
        self.emotions = ['angry', 'disgust', 'fear', 'happy', 'neutral', 'sad', 'surprise']
        
        if model_type == 'vgg16':
            self._build_vgg16(pretrained)
        else:
            self._build_custom_cnn()
    
    def _build_custom_cnn(self):
        """Construye la CNN personalizada original"""
        self.conv1 = nn.Conv2d(1, 32, kernel_size=3, padding=1)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=3, padding=1)
        self.conv3 = nn.Conv2d(64, 128, kernel_size=3, padding=1)
        
        self.pool = nn.MaxPool2d(2, 2)
        self.dropout = nn.Dropout(0.5)
        
        self.fc1 = nn.Linear(128 * 6 * 6, 512)
        self.fc2 = nn.Linear(512, self.num_classes)
        
    def _build_vgg16(self, pretrained=True):
        """Construye el modelo basado en VGG16"""
        # Cargar VGG16 preentrenado
        self.vgg16 = models.vgg16(pretrained=pretrained)
        
        # Modificar primera capa para aceptar imágenes en escala de grises
        self.vgg16.features[0] = nn.Conv2d(1, 64, kernel_size=3, padding=1)
        
        # Modificar clasificador para nuestras 7 emociones
        self.vgg16.classifier = nn.Sequential(
            nn.Linear(512 * 7 * 7, 4096),
            nn.ReLU(True),
            nn.Dropout(),
            nn.Linear(4096, 4096),
            nn.ReLU(True),
            nn.Dropout(),
            nn.Linear(4096, self.num_classes)
        )
    
    def forward(self, x):
        """Forward pass del modelo"""
        if self.model_type == 'vgg16':
            return self.vgg16(x)
        else:
            # CNN personalizada
            x = self.pool(F.relu(self.conv1(x)))
            x = self.pool(F.relu(self.conv2(x)))
            x = self.pool(F.relu(self.conv3(x)))
            
            x = x.view(-1, 128 * 6 * 6)
            x = F.relu(self.fc1(x))
            x = self.dropout(x)
            x = self.fc2(x)
            
            return x
    
    def predict_emotion(self, image_tensor, device='cpu'):
        """
        Predice la emoción de una imagen
        
        Args:
            image_tensor: Tensor de la imagen preprocesada
            device: Dispositivo (cpu/cuda)
            
        Returns:
            dict: Diccionario con predicciones y probabilidades
        """
        self.eval()
        self.to(device)
        
        with torch.no_grad():
            image_tensor = image_tensor.to(device)
            outputs = self(image_tensor)
            probabilities = F.softmax(outputs, dim=1)
            probabilities = probabilities.cpu().numpy()[0]
            
            # Obtener predicción principal
            predicted_idx = np.argmax(probabilities)
            predicted_emotion = self.emotions[predicted_idx]
            confidence = float(probabilities[predicted_idx])
            
            # Crear diccionario de resultados
            results = {
                'predicted_emotion': predicted_emotion,
                'confidence': confidence,
                'probabilities': {
                    emotion: float(prob) 
                    for emotion, prob in zip(self.emotions, probabilities)
                }
            }
            
            return results
    
    def get_model_info(self):
        """Retorna información del modelo"""
        total_params = sum(p.numel() for p in self.parameters())
        trainable_params = sum(p.numel() for p in self.parameters() if p.requires_grad)
        
        return {
            'model_type': self.model_type,
            'num_classes': self.num_classes,
            'emotions': self.emotions,
            'total_parameters': total_params,
            'trainable_parameters': trainable_params,
            'input_size': (1, 48, 48) if self.model_type == 'custom' else (1, 224, 224)
        }

class EmotionVGG16(EmotionCNN):
    """Clase específica para VGG16"""
    
    def __init__(self, num_classes=7, pretrained=True):
        super().__init__(num_classes=num_classes, model_type='vgg16', pretrained=pretrained)

class EmotionCustomCNN(EmotionCNN):
    """Clase específica para CNN personalizada"""
    
    def __init__(self, num_classes=7):
        super().__init__(num_classes=num_classes, model_type='custom')
