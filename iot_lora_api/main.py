# -------------------------- API MAIN ---------------------------
from fastapi import FastAPI
from routes import readings

app = FastAPI()

# -------------------------- DB ROUTES --------------------------
app.include_router(readings.router, prefix="/IoT_LoRa_Project", tags=["IoT LoRa Project Readings"])
