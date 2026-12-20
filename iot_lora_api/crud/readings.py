# ------------------------ READINGS CRUD ------------------------
from db import getConnection
from models.readings import (
    AddReading,
    GetSensorInfo,
    GetReadings,
    GetAllReadings,
    GetReadingsAVGdates
)
from datetime import datetime

# (add_reading)
def addReading(data: AddReading):
    conn = getConnection()
    if not conn: return None
    try:
        with conn.cursor() as cursor:
            cursor.execute("CALL add_reading(%s::integer, %s::double precision, %s::timestamp)", (data.id, data.value, data.timestamp))
            conn.commit()
            return {"MSG": "READING ADDED"}
    except Exception:
        conn.rollback()
        return None
    
# (add_reading_current)
def addReadingCurrent(data: AddReading):
    conn = getConnection()
    if not conn: return None
    try:
        with conn.cursor() as cursor:
            cursor.execute("CALL add_reading_current(%s::integer, %s::double precision)", (data.id, data.value))
            conn.commit()
            return {"MSG": "CURRENT READING ADDED"}
    except Exception:
        conn.rollback()
        return None

# (get_sensor_info)
def getSensorInfo(sensorID: int):
    conn = getConnection()
    if not conn: return None
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM get_sensor_info(%s)", (sensorID,))
            rows = cursor.fetchall()
            return [GetSensorInfo(name=r[0], model=r[1], zone=r[2], unit=r[3]) for r in rows]
    except Exception: return None

# (get_last_reading)
def getLastReading(sensorID: int):
    conn = getConnection()
    if not conn: return None
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM get_last_reading(%s)", (sensorID,))
            rows = cursor.fetchall()
            return [GetReadings(id=r[0], value=r[1], date=r[2]) for r in rows]
    except Exception: return None

# (get_last_reading_table)
def getLastReadingTable(sensorID: int):
    conn = getConnection()
    if not conn: return None
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM get_last_reading_table(%s)", (sensorID,))
            rows = cursor.fetchall()
            return [GetReadings(id=r[0], value=r[1], date=r[2]) for r in rows]
    except Exception: return None

# (get_readings_by_dates)
def getReadingsByDates(sensorID: int, start: datetime, end: datetime):
    conn = getConnection()
    if not conn: return None
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM get_readings_by_dates(%s, %s, %s)", (sensorID, start, end))
            rows = cursor.fetchall()
            return [GetReadings(id=r[0], value=r[1], date=r[2]) for r in rows]
    except Exception: return None

# (get_readings_avg_by_dates)
def getReadingsAVGdates(sensorID: int, start: datetime, end: datetime):
    conn = getConnection()
    if not conn: return None
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM get_readings_avg_by_dates(%s, %s, %s)", (sensorID, start, end))
            rows = cursor.fetchall()
            return [GetReadingsAVGdates(dates=r[0], avg=r[1]) for r in rows]
    except Exception: return None    

# (get_all_readings_by_dates)
def getAllReadingsByDates(start: datetime, end: datetime):
    conn = getConnection()
    if not conn: return None
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM get_all_readings_by_dates(%s, %s)", (start, end))
            rows = cursor.fetchall()
            return [GetAllReadings(text=r[0], value=r[1], date=r[2]) for r in rows]
    except Exception: return None