"""
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..",)))
"""

# ------------------------ DASHBOARD UI -------------------------
import flet as ft
from modules.functions import Functions
from datetime import datetime
class DashboardUI:

    def __init__(self, dashboardPage, dashboardInstance):
        self.dashboardPage = dashboardPage
        self.dashboardInstance = dashboardInstance
        self.functions = Functions()
        
        # ------------------------ UI ITEMS ------------------------- 
        self.soilHumidityCard = self.functions.infoCard(ft.Icons.WATER_OUTLINED, "Humedad del suelo", "---", "---")
        self.temperatureCard = self.functions.infoCard(ft.Icons.THERMOSTAT_AUTO_OUTLINED, "Temperatura ambiente", "---", "---")
        self.humidityCard = self.functions.infoCard(ft.Icons.WATER_DROP, "Humedad ambiente", "---", "---")
        self.pressureCard = self.functions.infoCard(ft.Icons.CLOUDY_SNOWING, "Presión atmosférica", "---", "---")
        self.waterLevelCard = self.functions.infoCard(ft.Icons.WATERFALL_CHART_ROUNDED, "Nivel de agua", "---", "---")
        self.dayLightCard = self.functions.infoCard(ft.Icons.WB_SUNNY, "Índice UV", "---", "---")
        self.temperatureCard_2 = self.functions.infoCard(ft.Icons.THERMOSTAT_AUTO, "Temperatura termocupla", "---", "---")

        self.soilHumidity = ft.GestureDetector(content=self.soilHumidityCard)
        self.temperatureBME280 = ft.GestureDetector(content=self.temperatureCard)
        self.humidityBME280 = ft.GestureDetector(content=self.humidityCard)
        self.pressureBME280 = ft.GestureDetector(content=self.pressureCard)
        self.waterLevel = ft.GestureDetector(content=self.waterLevelCard)
        self.dayLight = ft.GestureDetector(content=self.dayLightCard)
        self.temperatureDS18B20 = ft.GestureDetector(content=self.temperatureCard_2)

        self.relay_1 = ft.Switch(label="Relay 1")
        self.relay_2 = ft.Switch(label="Relay 2")

        self.refreshValuesButton = ft.IconButton(icon=ft.Icons.REFRESH_OUTLINED)

    # ---------------------- UI FUNCTIONS ----------------------- 
    def refreshLastReadings(self, values):
        for sensorId, value, rawDate in values:
            date = datetime.fromisoformat(rawDate)
            if sensorId == 0:
                self.soilHumidityCard.content.controls[1].value = f"{value:.2f} %"
                self.soilHumidityCard.content.controls[2].value = date.strftime("%Y-%m-%d %H:%M")
            elif sensorId == 1:
                self.temperatureCard.content.controls[1].value = f"{value:.2f} °C"
                self.temperatureCard.content.controls[2].value = date.strftime("%Y-%m-%d %H:%M")
            elif sensorId == 2:
                self.humidityCard.content.controls[1].value = f"{value:.2f} %"
                self.humidityCard.content.controls[2].value = date.strftime("%Y-%m-%d %H:%M")
            elif sensorId == 3:
                self.pressureCard.content.controls[1].value = f"{value:.2f} hPa"
                self.pressureCard.content.controls[2].value = date.strftime("%Y-%m-%d %H:%M")
            elif sensorId == 4:
                self.waterLevelCard.content.controls[1].value = "LLeno" if value == 0 else "Vacío"
                self.waterLevelCard.content.controls[2].value = date.strftime("%Y-%m-%d %H:%M")
            elif sensorId == 5:
                self.dayLightCard.content.controls[1].value = f"{value:.2f} %"
                self.dayLightCard.content.controls[2].value = date.strftime("%Y-%m-%d %H:%M")
            elif sensorId == 6:
                self.temperatureCard_2.content.controls[1].value = f"{value:.2f} °C"
                self.temperatureCard_2.content.controls[2].value = date.strftime("%Y-%m-%d %H:%M")

        self.dashboardPage.update()

    # ---------------------- UI CONTAINERS ----------------------
    def build(self):
        headerFrame = ft.Column([
            ft.Row([
                self.refreshValuesButton
            ],
            alignment=ft.MainAxisAlignment.END  
            ),
            ft.Container(height=10),
        ])

        dashboard = ft.GridView(
            expand=True,
            runs_count=3,  
            max_extent=250,
            child_aspect_ratio=1.5,
            controls=[
                self.soilHumidity, 
                self.temperatureBME280, 
                self.humidityBME280, 
                self.pressureBME280, 
                self.dayLight, 
                self.waterLevel, 
                self.temperatureDS18B20,
                self.relay_1,
                self.relay_2
                ],
        )

        # --------------------- MAIN CONTAINER ----------------------
        mainContainer=ft.Container(
            content=ft.Column(
                [
                    headerFrame,
                    dashboard
                ]
            ),
            expand=True,
            padding=ft.Padding(left=20, right=20, top=10, bottom=20),
        )
        return mainContainer

    
"""
def main(page: ft.Page):
    window = DashboardUI(page, None).build()
    page.add(window)
    page.update()
ft.app(target=main)
"""
