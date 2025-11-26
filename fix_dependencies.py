"""
Script para resolver conflictos de dependencias comunes.
"""

import subprocess
import sys


def run_command(cmd, description):
    """Ejecuta un comando y muestra el resultado."""
    print(f"\n{'='*60}")
    print(f"🔧 {description}")
    print(f"{'='*60}")
    print(f"Ejecutando: {cmd}\n")
    
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print("Advertencias:", result.stderr)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e}")
        print(f"Salida: {e.stdout}")
        print(f"Error: {e.stderr}")
        return False

def main():
    """Resuelve conflictos de dependencias."""
    print("=" * 60)
    print("SOLUCIONADOR DE CONFLICTOS DE DEPENDENCIAS")
    print("=" * 60)
    
    steps = [
        (
            'pip uninstall -y opencv-contrib-python',
            'Desinstalando opencv-contrib-python (conflicto con opencv-python)'
        ),
        (
            'pip install --upgrade "protobuf>=4.25.3,<5.0.0"',
            'Actualizando protobuf para compatibilidad con mediapipe'
        ),
        (
            'pip install --upgrade -r requirements.txt -r python_api/requirements.txt -r models/voice_ai_module/requirements.txt',
            'Reinstalando todas las dependencias con versiones correctas'
        ),
    ]
    
    success_count = 0
    for cmd, description in steps:
        if run_command(cmd, description):
            success_count += 1
        else:
            print(f"\n⚠️  El paso falló, pero continuando...")
    
    print("\n" + "=" * 60)
    print("RESUMEN")
    print("=" * 60)
    print(f"✅ {success_count}/{len(steps)} pasos completados")
    
    if success_count == len(steps):
        print("\n✅ Todos los conflictos deberían estar resueltos.")
        print("💡 Ejecuta 'python diagnose_environment.py' para verificar.")
    else:
        print("\n⚠️  Algunos pasos fallaron. Revisa los errores arriba.")
    
    return 0 if success_count == len(steps) else 1

if __name__ == "__main__":
    sys.exit(main())

