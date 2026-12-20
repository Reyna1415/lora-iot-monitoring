# ---------------------- TABLE WINDOW ------------------------
from ui.ui_table import TableUI
import flet as ft
import httpx
import datetime
from modules.config import API_URL

class Table:
    def __init__(self, app):
        self.app = app
        self.ui = TableUI(self.app.page, self)  
        self.startDate = datetime.datetime.combine(datetime.date.today(), datetime.time.min)
        self.endDate = datetime.datetime.combine(datetime.date.today(), datetime.time.max)
        self.ui.startDateLabel.value = f"Inicio: {datetime.date.today().strftime("%d/%m/%Y")}"
        self.ui.finishDateLabel.value = f"Inicio: {datetime.date.today().strftime("%d/%m/%Y")}"

        self.datePicker = ft.DatePicker(
            cancel_text="cancelar",
            confirm_text="aceptar",
            first_date=datetime.datetime(year=2026, month=1, day=1),
            last_date=datetime.datetime.today(),
            on_change=self.handleDateChange
        )
       
# ---------------------- TABLE SIGNALS ----------------------- 
        self.ui.dateStartButton.on_click = lambda e: self.setDate(True)
        self.ui.dateFinishButton.on_click = lambda e: self.setDate(False)

        self.ui.searchDateButton.on_click = lambda _: self.refreshValues()

# ----------------------- TABLE SLOTS ------------------------
    # SET DATE
    def setDate(self, type):
        self.dateType = type 
        self.app.page.open(self.datePicker)
    
    # HANDLE DATE CHANGE
    def handleDateChange(self, e):
        formatted = e.control.value.strftime('%d/%m/%Y')
        date = e.control.value.date()  
        
        if self.dateType:
            self.startDate = datetime.datetime.combine(date, datetime.time(0, 0, 0))
            self.ui.startDateLabel.value = f"Inicio: {formatted} 00:00:00"
        else:
            self.endDate = datetime.datetime.combine(date, datetime.time(23, 59, 59))
            self.ui.finishDateLabel.value = f"Final: {formatted} 23:59:59"
        
        self.app.page.update()

    # SHOW UI
    def show(self):
        self.app.content.content = self.ui.build()
        self.app.appbar.title = ft.Text(value="Tablas - Proyecto IoT")
        self.app.page.navigation_bar = self.app.navigationBar
        self.app.navigationBar.selected_index = 0
        self.app.page.appbar = self.app.appbar 
        self.app.page.update()
        self.refreshValues()

    # LOAD DATA
    def refreshValues(self):        
        try:
            self.originalData = []
            payload = {"start": self.startDate, "end": self.endDate}
            with httpx.Client() as requests:
                response = requests.get(f"{API_URL}/readings/all_readings_by_date", params=payload)
                if 200 <= response.status_code < 300:
                    self.originalData = [tuple(u.values()) for u in response.json()]
                else:
                    print(f"ERROR FETCHING READINGS:", response.text)
                    self.originalData = []
        except httpx.RequestError as e:
            print(f"CONNECTION ERROR: {e}")
            self.originalData = []

        # refresca la UI
        self.ui.setTableData(self.originalData)
        self.app.page.update()
                


