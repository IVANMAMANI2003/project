#!/usr/bin/env python3
"""
Script para verificar los registros de asistencia en PostgreSQL
"""

import sys
from datetime import datetime

import psycopg2


def check_attendance_records():
    """Verificar registros de asistencia en PostgreSQL"""
    try:
        # Conectar a PostgreSQL
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            database='attendance_system',
            user='postgres',
            password='123456'
        )
        
        cur = conn.cursor()
        
        print("🔍 Verificando registros de asistencia en PostgreSQL...")
        print("=" * 60)
        
        # 1. Verificar tabla de asistencias
        print("\n📋 TABLA: attendances")
        cur.execute("SELECT COUNT(*) FROM attendances")
        attendance_count = cur.fetchone()[0]
        print(f"Total de asistencias registradas: {attendance_count}")
        
        if attendance_count > 0:
            cur.execute("""
                SELECT id, student_id, attendance_date_time, type, status, 
                       emotion_detected, emotion_confidence, notes, image_path, created_at
                FROM attendances 
                ORDER BY created_at DESC 
                LIMIT 10
            """)
            attendances = cur.fetchall()
            
            print("\nÚltimas asistencias:")
            for att in attendances:
                print(f"  ID: {att[0]}")
                print(f"  Student ID: {att[1]}")
                print(f"  Fecha/Hora: {att[2]}")
                print(f"  Tipo: {att[3]}")
                print(f"  Estado: {att[4]}")
                print(f"  Emoción: {att[5]}")
                print(f"  Confianza: {att[6]}")
                print(f"  Notas: {att[7]}")
                print(f"  Imagen: {att[8]}")
                print(f"  Creado: {att[9]}")
                print("  " + "-" * 50)
        
        # 2. Verificar tabla de registros de emociones
        print("\n📋 TABLA: emotion_records")
        cur.execute("SELECT COUNT(*) FROM emotion_records")
        emotion_count = cur.fetchone()[0]
        print(f"Total de registros de emociones: {emotion_count}")
        
        if emotion_count > 0:
            cur.execute("""
                SELECT id, student_id, emotion_type, confidence_score, 
                       detection_timestamp, image_path, created_at
                FROM emotion_records 
                ORDER BY created_at DESC 
                LIMIT 10
            """)
            emotions = cur.fetchall()
            
            print("\nÚltimos registros de emociones:")
            for emo in emotions:
                print(f"  ID: {emo[0]}")
                print(f"  Student ID: {emo[1]}")
                print(f"  Emoción: {emo[2]}")
                print(f"  Confianza: {emo[3]}")
                print(f"  Timestamp: {emo[4]}")
                print(f"  Imagen: {emo[5]}")
                print(f"  Creado: {emo[6]}")
                print("  " + "-" * 50)
        
        # 3. Verificar tabla de sesiones de clase
        print("\n📋 TABLA: class_sessions")
        cur.execute("SELECT COUNT(*) FROM class_sessions")
        session_count = cur.fetchone()[0]
        print(f"Total de sesiones de clase: {session_count}")
        
        if session_count > 0:
            cur.execute("""
                SELECT id, course_code, instructor_name, session_date, 
                       start_time, end_time, created_at
                FROM class_sessions 
                ORDER BY created_at DESC 
                LIMIT 5
            """)
            sessions = cur.fetchall()
            
            print("\nÚltimas sesiones de clase:")
            for ses in sessions:
                print(f"  ID: {ses[0]}")
                print(f"  Curso: {ses[1]}")
                print(f"  Instructor: {ses[2]}")
                print(f"  Fecha: {ses[3]}")
                print(f"  Inicio: {ses[4]}")
                print(f"  Fin: {ses[5]}")
                print(f"  Creado: {ses[6]}")
                print("  " + "-" * 50)
        
        # 4. Verificar tabla de logs del sistema
        print("\n📋 TABLA: system_logs")
        cur.execute("SELECT COUNT(*) FROM system_logs")
        log_count = cur.fetchone()[0]
        print(f"Total de logs del sistema: {log_count}")
        
        if log_count > 0:
            cur.execute("""
                SELECT id, log_level, message, module, timestamp, created_at
                FROM system_logs 
                ORDER BY created_at DESC 
                LIMIT 10
            """)
            logs = cur.fetchall()
            
            print("\nÚltimos logs del sistema:")
            for log in logs:
                print(f"  ID: {log[0]}")
                print(f"  Nivel: {log[1]}")
                print(f"  Mensaje: {log[2]}")
                print(f"  Módulo: {log[3]}")
                print(f"  Timestamp: {log[4]}")
                print(f"  Creado: {log[5]}")
                print("  " + "-" * 50)
        
        conn.close()
        print("\n✅ Verificación completada")
        
    except Exception as e:
        print(f"❌ Error verificando registros: {e}")

if __name__ == "__main__":
    check_attendance_records()
