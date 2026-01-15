# database.py - Local patient records
import sqlite3
import json
from datetime import datetime
from pathlib import Path

class PatientDB:
    def __init__(self, db_path="patients.db"):
        self.db_path = Path(db_path)
        self.init_db()
    
    def init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Patients table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT UNIQUE,
            name TEXT,
            age INTEGER,
            gender TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            symptoms TEXT,
            priority TEXT,
            recommendations TEXT,
            vital_signs TEXT,
            audio_file TEXT
        )
        ''')
        
        # Protocols table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS protocols (
            id INTEGER PRIMARY KEY,
            name TEXT,
            steps TEXT,
            keywords TEXT
        )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_patient(self, data):
        """Add a new patient record"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
        INSERT INTO patients 
        (patient_id, name, age, gender, symptoms, priority, recommendations, vital_signs, audio_file)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('patient_id', f"PAT_{datetime.now().strftime('%Y%m%d_%H%M%S')}"),
            data.get('name', 'Unknown'),
            data.get('age', 0),
            data.get('gender', 'Not specified'),
            json.dumps(data.get('symptoms', [])),
            data.get('priority', 'UNKNOWN'),
            json.dumps(data.get('recommendations', [])),
            json.dumps(data.get('vital_signs', {})),
            data.get('audio_file', '')
        ))
        
        conn.commit()
        patient_id = cursor.lastrowid
        conn.close()
        
        return patient_id
    
    def get_recent_cases(self, limit=10):
        """Get recent cases for dashboard"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
        SELECT * FROM patients 
        ORDER BY timestamp DESC 
        LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    