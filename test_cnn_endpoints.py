#!/usr/bin/env python3
"""
Script de pruebas para los endpoints de CNN Emotion Analysis
Prueba todos los endpoints disponibles y muestra el estado de cada uno
"""

import requests
import json
import base64
from datetime import datetime
import os

# Configuración
FRONTEND_URL = "http://localhost:4200"
BACKEND_URL = "http://localhost:8080"
PYTHON_API_URL = "http://localhost:5000"

# Colores para output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_header(text):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text.center(60)}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")

def print_success(text):
    print(f"{Colors.GREEN}[OK] {text}{Colors.END}")

def print_error(text):
    print(f"{Colors.RED}[ERROR] {text}{Colors.END}")

def print_warning(text):
    print(f"{Colors.YELLOW}[WARNING] {text}{Colors.END}")

def print_info(text):
    print(f"{Colors.CYAN}[INFO] {text}{Colors.END}")

def test_endpoint(method, url, data=None, headers=None, description=""):
    """Prueba un endpoint específico"""
    try:
        print(f"\n{Colors.PURPLE}[TEST] Probando: {description}{Colors.END}")
        print(f"   {method} {url}")
        
        if method.upper() == "GET":
            response = requests.get(url, headers=headers, timeout=10)
        elif method.upper() == "POST":
            response = requests.post(url, json=data, headers=headers, timeout=30)
        else:
            print_error(f"Método {method} no soportado")
            return False
            
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            print_success(f"OK - {description}")
            try:
                json_response = response.json()
                if isinstance(json_response, dict):
                    # Mostrar información relevante
                    if 'status' in json_response:
                        print(f"   Status: {json_response['status']}")
                    if 'service' in json_response:
                        print(f"   Service: {json_response['service']}")
                    if 'success' in json_response:
                        print(f"   Success: {json_response['success']}")
                    if 'message' in json_response:
                        print(f"   Message: {json_response['message']}")
                return True
            except:
                print(f"   Response: {response.text[:200]}...")
                return True
        elif response.status_code == 404:
            print_error(f"NOT FOUND - {description}")
            print(f"   El endpoint no existe o el servidor no está ejecutándose")
            return False
        elif response.status_code == 503:
            print_warning(f"SERVICE UNAVAILABLE - {description}")
            print(f"   El servicio está ejecutándose pero hay problemas internos")
            try:
                json_response = response.json()
                print(f"   Details: {json.dumps(json_response, indent=2)}")
            except:
                print(f"   Response: {response.text}")
            return False
        else:
            print_error(f"ERROR {response.status_code} - {description}")
            print(f"   Response: {response.text[:200]}...")
            return False
            
    except requests.exceptions.ConnectionError:
        print_error(f"CONNECTION ERROR - {description}")
        print(f"   No se puede conectar a {url}")
        return False
    except requests.exceptions.Timeout:
        print_error(f"TIMEOUT - {description}")
        return False
    except Exception as e:
        print_error(f"EXCEPTION - {description}")
        print(f"   Error: {str(e)}")
        return False

def create_test_image_base64():
    """Crea una imagen de prueba en base64"""
    # Imagen de prueba muy simple (1x1 pixel PNG)
    test_image_bytes = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChAI9jU77zgAAAABJRU5ErkJggg=="
    )
    return base64.b64encode(test_image_bytes).decode('utf-8')

def main():
    print_header("PRUEBAS DE ENDPOINTS CNN EMOTION ANALYSIS")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Headers comunes
    headers = {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }
    
    results = {}
    
    # 1. VERIFICAR SERVICIOS BASE
    print_header("1. VERIFICACIÓN DE SERVICIOS BASE")
    
    # Python API
    results['python_health'] = test_endpoint(
        "GET", f"{PYTHON_API_URL}/health", 
        description="Python API Health Check"
    )
    
    # Backend directo (sin proxy)
    results['backend_direct'] = test_endpoint(
        "GET", f"{BACKEND_URL}/api/cnn-emotions/health",
        description="Backend Direct Health Check"
    )
    
    # 2. ENDPOINTS A TRAVÉS DEL PROXY (Frontend)
    print_header("2. ENDPOINTS A TRAVÉS DEL PROXY (FRONTEND)")
    
    # Health check
    results['proxy_health'] = test_endpoint(
        "GET", f"{FRONTEND_URL}/api/cnn-emotions/health",
        description="Health Check (via proxy)"
    )
    
    # Statistics
    results['proxy_stats'] = test_endpoint(
        "GET", f"{FRONTEND_URL}/api/cnn-emotions/statistics",
        description="Statistics (via proxy)"
    )
    
    # Predictions
    results['proxy_predictions'] = test_endpoint(
        "GET", f"{FRONTEND_URL}/api/cnn-emotions/predictions?page=0&size=50",
        description="Predictions List (via proxy)"
    )
    
    # Model info
    results['proxy_model_info'] = test_endpoint(
        "GET", f"{FRONTEND_URL}/api/cnn-emotions/model-info",
        description="Model Info (via proxy)"
    )
    
    # 3. ENDPOINT DE ANÁLISIS
    print_header("3. ENDPOINT DE ANÁLISIS")
    
    # Análisis de imagen
    test_image = create_test_image_base64()
    analysis_data = {
        "image_base64": test_image,
        "model_type": "custom",
        "detect_faces": True,
        "save_prediction": False,
        "context_type": "analysis"
    }
    
    results['proxy_analyze'] = test_endpoint(
        "POST", f"{FRONTEND_URL}/api/cnn-emotions/analyze",
        data=analysis_data,
        headers=headers,
        description="Emotion Analysis (via proxy)"
    )
    
    # 4. ENDPOINTS DIRECTOS DEL BACKEND
    print_header("4. ENDPOINTS DIRECTOS DEL BACKEND")
    
    results['backend_analyze'] = test_endpoint(
        "POST", f"{BACKEND_URL}/api/cnn-emotions/analyze",
        data=analysis_data,
        headers=headers,
        description="Emotion Analysis (backend direct)"
    )
    
    # 5. ENDPOINTS DE PYTHON API
    print_header("5. ENDPOINTS DE PYTHON API")
    
    # Endpoint básico de emociones
    python_data = {
        "image_base64": test_image
    }
    
    results['python_emotions'] = test_endpoint(
        "POST", f"{PYTHON_API_URL}/emotions",
        data=python_data,
        headers=headers,
        description="Python Basic Emotions"
    )
    
    # Endpoint CNN (si está disponible)
    results['python_cnn'] = test_endpoint(
        "POST", f"{PYTHON_API_URL}/analyze_emotion_cnn",
        data=python_data,
        headers=headers,
        description="Python CNN Emotions"
    )
    
    # 6. RESUMEN DE RESULTADOS
    print_header("6. RESUMEN DE RESULTADOS")
    
    total_tests = len(results)
    passed_tests = sum(1 for result in results.values() if result)
    
    print(f"\n{Colors.BOLD}Resultados de las pruebas:{Colors.END}")
    print(f"Total de pruebas: {total_tests}")
    print(f"Pruebas exitosas: {Colors.GREEN}{passed_tests}{Colors.END}")
    print(f"Pruebas fallidas: {Colors.RED}{total_tests - passed_tests}{Colors.END}")
    
    print(f"\n{Colors.BOLD}Detalle por servicio:{Colors.END}")
    for test_name, result in results.items():
        status = f"{Colors.GREEN}[PASS]{Colors.END}" if result else f"{Colors.RED}[FAIL]{Colors.END}"
        print(f"  {test_name}: {status}")
    
    # 7. DIAGNÓSTICO Y RECOMENDACIONES
    print_header("7. DIAGNÓSTICO Y RECOMENDACIONES")
    
    if not results.get('python_health', False):
        print_error("Python API no está ejecutándose")
        print("   Solución: Ejecutar 'python python_api/app.py'")
    
    if not results.get('backend_direct', False):
        print_error("Backend Spring Boot no está ejecutándose")
        print("   Solución: Ejecutar 'mvn spring-boot:run' en el directorio backend")
    
    if results.get('backend_direct', False) and not results.get('proxy_health', False):
        print_error("Proxy del frontend no está funcionando")
        print("   Solución: Verificar proxy.conf.json y reiniciar Angular con 'ng serve --proxy-config proxy.conf.json'")
    
    if results.get('proxy_health', False) and not results.get('proxy_analyze', False):
        print_warning("Health check funciona pero análisis falla")
        print("   Posible causa: Problemas con el modelo CNN o comunicación con Python API")
    
    print(f"\n{Colors.BOLD}{Colors.GREEN}Pruebas completadas!{Colors.END}")

if __name__ == "__main__":
    main()
