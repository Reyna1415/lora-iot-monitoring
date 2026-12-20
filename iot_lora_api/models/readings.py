
# ----------------------- READINGS MODELS -----------------------
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# (add_reading) / (add_reading_current)
class AddReading(BaseModel):
    id: int 
    value: float
    timestamp: Optional[datetime] = None

# (get_sensor_info)
class GetSensorInfo(BaseModel):
    name: str 
    model: str
    zone: str
    unit: str

# (get_last_reading) / (get_readings_by_dates) / (get_last_reading_table)
class GetReadings(BaseModel):
    id: int 
    value: float
    date: datetime

# (get_readings_avg_by_dates)
class GetReadingsAVGdates(BaseModel):
    dates: datetime
    avg: float

#(get_all_readings_by_dates)
class GetAllReadings(BaseModel):
    text: str 
    value: float
    date: datetime



