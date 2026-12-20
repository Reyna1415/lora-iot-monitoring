# ------------------------ REDINGS ROUTE ------------------------
from fastapi import APIRouter, HTTPException, Query
from models.readings import (
    AddReading,
    GetSensorInfo,
    GetReadings,
    GetAllReadings,
    GetReadingsAVGdates
)
import crud.readings
from datetime import datetime
router = APIRouter()

# POST: (add_reading)
@router.post("/readings")
def addReading(data: AddReading):
    result = crud.readings.addReading(data)
    if not result: raise HTTPException(status_code=500, detail="ERROR AT ADDING READING")
    return result

# POST: (add_reading_current)
@router.post("/readings/current")
def addReadingCurrent(data: AddReading):
    result = crud.readings.addReadingCurrent(data)
    if not result: raise HTTPException(status_code=500, detail="ERROR AT ADDING CURRENT READING")
    return result

# GET: (get_sensor_info)
@router.get("/readings/sensor_info",response_model=list[GetSensorInfo])
def getSensorInfo(sensorID: int = Query(...)):
    result = crud.readings.getSensorInfo(sensorID)
    if not result: raise HTTPException(status_code=404, detail="SENSOR INFO NOT FOUND")
    return result

# GET: (get_last_reading)
@router.get("/readings/last_reading",response_model=list[GetReadings])
def getLastReading(sensorID: int = Query(...)):
    result = crud.readings.getLastReading(sensorID)
    if not result: raise HTTPException(status_code=404, detail="LAST READING NOT FOUND")
    return result

# GET: (get_last_reading_table)
@router.get("/readings/last_reading_table",response_model=list[GetReadings])
def getLastReadingTable(sensorID: int = Query(...)):
    result = crud.readings.getLastReadingTable(sensorID)
    if not result: raise HTTPException(status_code=404, detail="LAST READING NOT FOUND")
    return result

# GET: (get_readings_by_dates)
@router.get("/readings/readings_by_date",response_model=list[GetReadings])
def getReadingsByDates(sensorID: int = Query(...), start: datetime = Query(...), end: datetime = Query(...)):
    result = crud.readings.getReadingsByDates(sensorID, start, end)
    if not result: raise HTTPException(status_code=404, detail="READINGS BY DATES NOT FOUND")
    return result

# GET: (get_all_readings_by_dates)
@router.get("/readings/all_readings_by_date",response_model=list[GetAllReadings])
def getAllReadingsByDates(start: datetime = Query(...), end: datetime = Query(...)):
    result = crud.readings.getAllReadingsByDates(start, end)
    if not result: raise HTTPException(status_code=404, detail="READINGS BY DATES NOT FOUND")
    return result

# GET: (get_readings_avg_by_dates)
@router.get("/readings/readings_avg_date",response_model=list[GetReadingsAVGdates])
def getReadingsAVGdates(sensorID: int = Query(...), start: datetime = Query(...), end: datetime = Query(...)):
    result = crud.readings.getReadingsAVGdates(sensorID, start, end)
    if not result: raise HTTPException(status_code=404, detail="READINGS BY DATES NOT FOUND")
    return result