# ---------------------- DASHBOARD WINDOW ------------------------
from ui.ui_dashboard import DashboardUI
import flet as ft
import httpx
import socket
from modules.config import API_URL, RPI_IP, RPI_UDP_PORT

class Dashboard:
    def __init__(self, app):
        self.app = app
        self.ui = DashboardUI(self.app.page, self)  
       
# ---------------------- DASHBOARD SIGNALS ----------------------- 
        self.ui.refreshValuesButton.on_click = lambda _: self.sendToRaspberry(0, 7)
        self.ui.dayLight.on_tap = lambda _:  self.sendToRaspberry(1, 5)
        self.ui.soilHumidity.on_tap = lambda _:  self.sendToRaspberry(2, 0)
        self.ui.temperatureBME280.on_tap = lambda _: self.sendToRaspberry(3, 1)
        self.ui.humidityBME280.on_tap = lambda _: self.sendToRaspberry(4, 2)
        self.ui.pressureBME280.on_tap = lambda _: self.sendToRaspberry(5, 3)
        self.ui.waterLevel.on_tap = lambda _: self.sendToRaspberry(6, 4)
        self.ui.temperatureDS18B20.on_tap = lambda _: self.sendToRaspberry(7, 6)
        self.ui.relay_1.on_change = lambda _: self.relayStates(1, self.ui.relay_1.value)
        self.ui.relay_2.on_change = lambda _: self.relayStates(2, self.ui.relay_2.value)
    

# ----------------------- DASHBOARD SLOTS ------------------------
    def relayStates(self, relay, state):
        match relay:
            case 1:
                if state: self.sendToRaspberry(8, None)
                else:     self.sendToRaspberry(9, None)
            case 2:
                if state: self.sendToRaspberry(10, None)
                else:     self.sendToRaspberry(11, None)

    def sendToRaspberry(self, command, sensorID):
        mensaje = str(command).encode()
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.sendto(mensaje, (RPI_IP, RPI_UDP_PORT))
        if sensorID == 7: self.refreshValues(False)
        if sensorID != None: self.refreshIndividualValue(sensorID)

    # SHOW UI
    def show(self):
        self.app.content.content = self.ui.build()
        self.app.appbar.title = ft.Text(value="Dashboard - Proyecto IoT")
        self.app.page.navigation_bar = self.app.navigationBar
        self.app.navigationBar.selected_index = 0
        self.app.page.appbar = self.app.appbar 
        self.app.page.update()
        self.refreshValues(True)

    
    def refreshIndividualValue(self, sensorID):
        try:
            self.lastReadings = []
            with httpx.Client() as requests:
                payload = {"sensorID": sensorID}
                response = requests.get(f"{API_URL}/readings/last_reading", params=payload)
                if 200 <= response.status_code < 300:
                    data = response.json()
                    self.lastReadings.extend([tuple(u.values()) for u in data])
                else:
                    print(f"ERROR FETCHING LAST READINGS FOR SENSOR {sensorID}:", response.text)
        except httpx.RequestError as e:
            print(f"CONNECTION ERROR: {e}")
            self.lastReadings = []

        # refresca la UI
        self.ui.refreshLastReadings(self.lastReadings)
        self.app.page.update()
                

    # LOAD DATA
    def refreshValues(self, init):
        try:
            self.lastReadings = []
            with httpx.Client() as requests:
                for sensorID in range(0, 7):  
                    payload = {"sensorID": sensorID}
                    if init: response = requests.get(f"{API_URL}/readings/last_reading_table", params=payload)
                    else: response = requests.get(f"{API_URL}/readings/last_reading", params=payload)
                    if 200 <= response.status_code < 300:
                        data = response.json()
                        self.lastReadings.extend([tuple(u.values()) for u in data])
                    else:
                        print(f"ERROR FETCHING LAST READINGS FOR SENSOR {sensorID}:",
                            response.text)
        except httpx.RequestError as e:
            print(f"CONNECTION ERROR: {e}")
            self.lastReadings = []

        # refresca la UI
        self.ui.refreshLastReadings(self.lastReadings)
        self.app.page.update()
                


