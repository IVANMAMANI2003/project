"""
Script de diagnóstico para verificar el entorno Python y detectar problemas comunes.
"""

import platform
import sys

try:
    from packaging import version
except ImportError:
    version = None


def check_python_version():
    """Verifica la versión de Python."""
    version = sys.version_info
    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("⚠️  Se requiere Python 3.8 o superior")
        return False
    return True

def check_numpy():
    """Verifica numpy y su versión."""
    try:
        import numpy as np
        print(f"✅ NumPy {np.__version__}")
        
        # Verificar si es numpy 2.x (puede causar problemas con scikit-learn antiguo)
        major_version = int(np.__version__.split('.')[0])
        if major_version >= 2:
            print("⚠️  NumPy 2.x detectado. Asegúrate de tener scikit-learn >= 1.3.0")
        
        return True
    except ImportError as e:
        print(f"❌ NumPy no está instalado: {e}")
        return False

def check_scikit_learn():
    """Verifica scikit-learn y su versión."""
    try:
        import sklearn
        print(f"✅ scikit-learn {sklearn.__version__}")
        
        # Verificar compatibilidad con numpy
        try:
            import numpy as np
            from sklearn.utils.validation import _is_arraylike_not_scalar
            print("✅ scikit-learn es compatible con numpy")
        except ImportError as e:
            print(f"❌ Error de compatibilidad scikit-learn/numpy: {e}")
            print("   Solución: pip install --upgrade scikit-learn>=1.3.0")
            return False
        
        return True
    except ImportError as e:
        print(f"❌ scikit-learn no está instalado: {e}")
        return False

def check_torch():
    """Verifica PyTorch y detecta problemas de DLL."""
    try:
        import torch
        print(f"✅ PyTorch {torch.__version__}")
        
        # Intentar cargar un tensor simple para detectar problemas de DLL
        try:
            x = torch.tensor([1.0, 2.0, 3.0])
            print("✅ PyTorch puede crear tensores correctamente")
            
            # Verificar CUDA
            if torch.cuda.is_available():
                print(f"✅ CUDA disponible: {torch.cuda.get_device_name(0)}")
            else:
                print("ℹ️  CUDA no disponible (usando CPU)")
            
            return True
        except Exception as e:
            print(f"❌ Error al usar PyTorch: {e}")
            print("\n🔧 Soluciones posibles:")
            print("   1. Reinstalar PyTorch:")
            if platform.system() == "Windows":
                print("      pip uninstall torch torchvision torchaudio")
                print("      pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu")
            else:
                print("      pip uninstall torch torchvision torchaudio")
                print("      pip install torch torchvision torchaudio")
            print("\n   2. Instalar Visual C++ Redistributables (Windows):")
            print("      https://aka.ms/vs/17/release/vc_redist.x64.exe")
            print("\n   3. Verificar que no haya conflictos con otras bibliotecas")
            return False
    except ImportError as e:
        print(f"❌ PyTorch no está instalado: {e}")
        print("   Instalar con: pip install torch>=2.0.0")
        return False
    except OSError as e:
        print(f"❌ Error de DLL al cargar PyTorch: {e}")
        print("\n🔧 Soluciones:")
        print("   1. Reinstalar PyTorch (CPU-only para evitar problemas):")
        print("      pip uninstall torch torchvision torchaudio")
        print("      pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu")
        print("\n   2. Instalar Visual C++ Redistributables:")
        print("      https://aka.ms/vs/17/release/vc_redist.x64.exe")
        print("\n   3. Reiniciar el sistema después de instalar los redistributables")
        return False

def check_transformers():
    """Verifica transformers."""
    try:
        import transformers
        print(f"✅ transformers {transformers.__version__}")
        return True
    except ImportError as e:
        print(f"❌ transformers no está instalado: {e}")
        return False

def check_opencv():
    """Verifica OpenCV."""
    try:
        import cv2
        print(f"✅ OpenCV {cv2.__version__}")
        
        # Verificar si hay opencv-contrib-python instalado (puede causar conflictos)
        try:
            import pkg_resources
            installed_packages = [pkg.key for pkg in pkg_resources.working_set]
            if 'opencv-contrib-python' in installed_packages:
                print("⚠️  opencv-contrib-python está instalado. Puede causar conflictos con opencv-python.")
                print("   Solución: pip uninstall opencv-contrib-python")
        except:
            pass
        
        return True
    except ImportError as e:
        print(f"❌ OpenCV no está instalado: {e}")
        return False

def check_librosa():
    """Verifica librosa."""
    try:
        import librosa
        print(f"✅ librosa {librosa.__version__}")
        return True
    except ImportError as e:
        print(f"❌ librosa no está instalado: {e}")
        return False

def check_dependency_conflicts():
    """Verifica conflictos de dependencias."""
    if version is None:
        print("⚠️  No se puede verificar conflictos (packaging no instalado)")
        return True
    
    try:
        import pkg_resources
        
        conflicts = []
        
        # Verificar protobuf para mediapipe
        try:
            protobuf_pkg = pkg_resources.get_distribution('protobuf')
            protobuf_version = version.parse(protobuf_pkg.version)
            if protobuf_version < version.parse('4.25.3'):
                conflicts.append(('protobuf', protobuf_pkg.version, '>=4.25.3', 'mediapipe'))
        except:
            pass
        
        # Verificar numpy para opencv-contrib-python
        try:
            import numpy as np
            numpy_version = version.parse(np.__version__)
            installed_packages = [pkg.key for pkg in pkg_resources.working_set]
            if 'opencv-contrib-python' in installed_packages:
                if numpy_version < version.parse('2.0.0'):
                    conflicts.append(('numpy', np.__version__, '>=2.0.0', 'opencv-contrib-python'))
        except:
            pass
        
        if conflicts:
            print("\n⚠️  CONFLICTOS DE DEPENDENCIAS DETECTADOS:")
            print("-" * 60)
            for pkg_name, current_ver, required_ver, required_by in conflicts:
                print(f"❌ {pkg_name} {current_ver} (requerido: {required_ver} por {required_by})")
            print("\n🔧 Soluciones:")
            if any('opencv-contrib-python' in str(c) for c in conflicts):
                print("   1. Desinstalar opencv-contrib-python:")
                print("      pip uninstall opencv-contrib-python")
            if any('protobuf' in str(c) for c in conflicts):
                print("   2. Actualizar protobuf:")
                print("      pip install --upgrade 'protobuf>=4.25.3,<5.0.0'")
            return False
        else:
            return True
    except Exception as e:
        print(f"⚠️  No se pudieron verificar conflictos: {e}")
        return True

def main():
    """Ejecuta todas las verificaciones."""
    print("=" * 60)
    print("DIAGNÓSTICO DEL ENTORNO PYTHON")
    print("=" * 60)
    print(f"\nSistema: {platform.system()} {platform.release()}")
    print(f"Arquitectura: {platform.machine()}\n")
    
    results = []
    
    print("📦 VERIFICANDO PAQUETES BÁSICOS:")
    print("-" * 60)
    results.append(("Python", check_python_version()))
    results.append(("NumPy", check_numpy()))
    results.append(("scikit-learn", check_scikit_learn()))
    
    print("\n🤖 VERIFICANDO PAQUETES DE IA:")
    print("-" * 60)
    results.append(("PyTorch", check_torch()))
    results.append(("transformers", check_transformers()))
    
    print("\n🎤 VERIFICANDO PAQUETES DE AUDIO/VISIÓN:")
    print("-" * 60)
    results.append(("OpenCV", check_opencv()))
    results.append(("librosa", check_librosa()))
    
    print("\n🔍 VERIFICANDO CONFLICTOS DE DEPENDENCIAS:")
    print("-" * 60)
    results.append(("Sin conflictos", check_dependency_conflicts()))
    
    print("\n" + "=" * 60)
    print("RESUMEN:")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅" if result else "❌"
        print(f"{status} {name}")
    
    print(f"\n{passed}/{total} verificaciones pasadas")
    
    if passed < total:
        print("\n⚠️  Hay problemas en el entorno. Revisa las soluciones sugeridas arriba.")
        print("\n💡 Comando rápido para reinstalar dependencias:")
        print("   pip install --upgrade -r requirements.txt -r python_api/requirements.txt -r models/voice_ai_module/requirements.txt")
        return 1
    else:
        print("\n✅ El entorno está configurado correctamente!")
        return 0

if __name__ == "__main__":
    sys.exit(main())

