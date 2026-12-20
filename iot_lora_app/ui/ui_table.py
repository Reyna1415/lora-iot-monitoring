"""
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..",)))
"""

# ------------------------ TABLE UI -------------------------
import flet as ft
from modules.functions import Functions
class TableUI:

    def __init__(self, tablePage, tableInstance):
        self.tablePage = tablePage
        self.tableInstance = tableInstance
        self.functions = Functions()
        self.table = ft.Column(scroll="adaptive")
        self.selectedClient = [None] * 6
        self.originalData = []
        
        # ------------------------ UI ITEMS ------------------------- 
        
        self.startDateLabel = ft.Text(value="Inicio: 00/00/0000")
        self.finishDateLabel = ft.Text(value="Final: 00/00/0000")

        # BUTTONS
        self.dateStartButton = ft.ElevatedButton(text="Fecha inicio", icon=ft.Icons.CALENDAR_MONTH, width=135, height=35)
        self.dateFinishButton = ft.ElevatedButton(text="Fecha final", icon=ft.Icons.CALENDAR_MONTH, width=125, height=35)
        self.searchDateButton = ft.IconButton(icon=ft.Icons.SEARCH)

        # TEXT FIELDS
        self.itemSearch = Functions().windowTextField("Buscar registro", ft.Icons.EDIT_NOTE, self)
        self.itemSearch.on_change = lambda e: self.filterTable(e.control.value) 
        
        # TABLE HEADER
        self.tableHeader = ft.Container(
            content=ft.Row([
                self.functions.dataTableHeader("Sensor"),
                self.functions.dataTableHeader("Valor"),
                self.functions.dataTableHeader("Fecha"),
            ],
                expand=True,
                alignment=ft.MainAxisAlignment.SPACE_EVENLY,
            ),
            bgcolor=ft.Colors.SECONDARY_CONTAINER,
            padding=ft.Padding(left=10, top=10, right=0, bottom=10),
            border_radius=5
        )

        
    # SET TABLE DATA
    def setTableData(self, data):
        self.originalData = data  
        self.filterTable("")  

    # FILTER TABLE
    def filterTable(self, query):
        filteredData = [client for client in self.originalData if query.lower() in str(client).lower()]
        self.selectedClient = [None] * 6
        rows = []
        def handle_select(e, rowIndex):
            for r in self.table.controls:
                r.bgcolor = ft.Colors.SURFACE_CONTAINER_HIGHEST
            self.table.controls[rowIndex].bgcolor = ft.Colors.SECONDARY_CONTAINER
            self.tablePage.update()
            self.selectedClient = filteredData[rowIndex]  
        
        for index, client in enumerate(filteredData):
            row = ft.Container(
                content=ft.Row(
                    controls=[ft.Text(str(value) if value is not None else "", expand=True) for value in client],
                ),
                bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                height=50,
                padding=ft.Padding(left=10, top=0, right=0, bottom=0),
                on_click=lambda e, rowId=index: handle_select(e, rowId)
            )
            rows.append(row)

        self.table.controls = rows
        self.tablePage.update()


    # ---------------------- UI FUNCTIONS ----------------------- 
    

    # ---------------------- UI CONTAINERS ----------------------
    def build(self):
        headerFrame = ft.Column([
            ft.Row([
                self.itemSearch,
            ],
            alignment=ft.MainAxisAlignment.END  
            ),
            ft.Container(height=10),
        ])

        self.dateFrame = ft.Row([
            self.dateStartButton,
            self.startDateLabel,
            self.dateFinishButton,
            self.finishDateLabel,
            self.searchDateButton
        ])

        tableFrame = ft.Container(
            content=self.table,
            expand=True
        )


        # --------------------- MAIN CONTAINER ----------------------
        mainContainer=ft.Container(
            content=ft.Column(
                [
                    headerFrame,
                    self.dateFrame,
                    self.tableHeader,
                    tableFrame

                ]
            ),
            expand=True,
            padding=ft.Padding(left=20, right=20, top=10, bottom=20),
        )
        return mainContainer

    
"""
def main(page: ft.Page):
    window = TableUI(page, None).build()
    page.add(window)
    page.update()
ft.app(target=main)
"""
