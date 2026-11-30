import sqlite3
from datetime import datetime, timedelta
import random

DB_NAME = "database.db"

def init_database():
    """Initializes the local SQL database schema for Kajiado deployment."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS asthma_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            location TEXT NOT NULL,
            temperature REAL NOT NULL,
            humidity REAL NOT NULL,
            pollen_count INTEGER NOT NULL,
            status TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def determine_status(temp, hum, pollen, location_name):
    """
    Lifesaving algorithm custom-tuned for Kajiado microclimates.
    Flags highland cold spasms, urban pollution, or low-altitude arid dust threats.
    """
    # 🔴 RED ALERT CONDITIONS
    if temp < 14.5:  
        return "Red (Cold Spasm Risk)"
    if temp > 32.5 or hum < 22:  
        return "Red (Arid/Dust Risk)"
    if pollen > 90:
        return "Red (High Particulate Alert)"
        
    # 🟢 GREEN STATUS: Safe atmospheric pocket
    if 19.0 <= temp <= 26.5 and 40 <= hum <= 65 and pollen < 30:
        return "Green (Safe Air Quality)"
        
    # ⚪ GREY STATUS: Moderate tracking risk
    return "Grey (Moderate Risk)"

def seed_database_baseline():
    """Seeds the SQL archive with an initial baseline record set."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM asthma_logs")
    if cursor.fetchone()[0] > 0:
        conn.close()
        return

    locations = ["Lake Magadi", "Shompole", "Mashuru", "Namanga", "Isinya", 
                 "Ngong Hills", "Loitokitok", "Kiserian", "Kitengela", "Kajiado Town"]
                 
    base_time = datetime.now() - timedelta(days=5)
    for loc in locations:
        for i in range(3):  
            log_time = base_time + timedelta(hours=i * 24)
            if loc in ["Ngong Hills", "Loitokitok", "Kiserian"]:
                temp = round(random.uniform(12.0, 16.5), 1)
                hum = round(random.uniform(60.0, 80.0), 1)
            else:
                temp = round(random.uniform(33.0, 36.5), 1)
                hum = round(random.uniform(16.0, 24.0), 1)
                
            pollen = random.randint(15, 85)
            status = determine_status(temp, hum, pollen, loc)
            
            cursor.execute('''
                INSERT INTO asthma_logs (timestamp, location, temperature, humidity, pollen_count, status)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (log_time.strftime("%Y-%m-%d %H:%M:%S"), loc, temp, hum, pollen, status))
            
    conn.commit()
    conn.close()

init_database()
seed_database_baseline()