#!/usr/bin/env python3
import psycopg2

conn = psycopg2.connect(host='localhost', port=5432, database='attendance_system', user='postgres', password='123456')
cur = conn.cursor()

print("📊 REGISTROS DE EMOCIONES:")
cur.execute("SELECT student_id, emotion_type, confidence_score, detection_timestamp FROM emotion_records ORDER BY created_at DESC LIMIT 5")
records = cur.fetchall()

for r in records:
    print(f"  Student: {r[0]}, Emoción: {r[1]}, Confianza: {r[2]}, Fecha: {r[3]}")

print("\n📊 REGISTROS DE ASISTENCIAS:")
cur.execute("SELECT id, student_id, attendance_date_time, type, status FROM attendances ORDER BY created_at DESC LIMIT 5")
attendances = cur.fetchall()

for a in attendances:
    print(f"  ID: {a[0]}, Student: {a[1]}, Fecha: {a[2]}, Tipo: {a[3]}, Estado: {a[4]}")

conn.close()
