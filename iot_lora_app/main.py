# ---------------------------- MAIN -----------------------------
# LIBRARIES
import flet as ft
# MAIN PAGES
from modules.dashboard import Dashboard
from modules.table import Table

# ----------------------- SCREEN MANAGER ------------------------
class ScreenManager:
    def __init__(self, app):
        self.app = app
        self.currentView = None

    # CHANGE VIEW
    def changeView(self, newView):
        if self.currentView == newView: return
        if hasattr(self.currentView, "hide"): self.currentView.hide()
        self.currentView = newView
        self.currentView.show()
            
    # CHANGE VIEW DIALOG
    def changeViewDialog(self,newView,type):
        self.currentView = newView
        self.currentView.show(type)

    # SWIPE VIEW
    def swipeView(self, e, index):
        views = {
            0: self.app.dashboard,
            1: self.app.dashboard,
            2: self.app.dashboard,
        }
        maxIndex = len(views) - 1  
        if e.delta_x > 30 and index > 0:  self.changeView(views.get(index - 1))
        elif e.delta_x < -30 and index < maxIndex: self.changeView(views.get(index + 1))

# -------------------------- MAIN APP ---------------------------
class App:
    def __init__(self, page):

        # MAIN PAGE
        self.page = page
        self.page.title = "Proyecto IoT"
        self.page.vertical_alignment = ft.MainAxisAlignment.CENTER
        self.page.padding = 0    
        self.content = ft.Container(expand=True)
        self.page.add(self.content)
        
        # APP THEME
        savedTheme = self.page.client_storage.get("remember/theme")
        savedColor = self.page.client_storage.get("remember/color")

        if savedTheme is None: savedTheme = ft.ThemeMode.LIGHT
        else: savedTheme = ft.ThemeMode[savedTheme.split(".")[-1]]
        
        if savedColor is None: savedColor = ft.Colors.BLUE
        else: savedColor = getattr(ft.Colors, savedColor.split(".")[-1])
    
        self.page.theme_mode = savedTheme
        self.page.theme = ft.Theme(
            color_scheme_seed=savedColor,
            color_scheme=ft.ColorScheme(
                error=ft.Colors.RED,   
            )
        )
        
        self.colorOptions = {
            "Morado oscuro": ft.Colors.DEEP_PURPLE,
            "Añil ": ft.Colors.INDIGO,
            "Azul": ft.Colors.BLUE,
            "Verde azulado": ft.Colors.TEAL,
            "Verde": ft.Colors.GREEN,
            "Amarillo": ft.Colors.YELLOW,
            "Naranja": ft.Colors.ORANGE,
            "Naranja oscuro": ft.Colors.DEEP_ORANGE,
            "Rosado": ft.Colors.PINK,
        }
        self.colorSelector = ft.Container(
            content=ft.Row(
                controls=[
                    ft.PopupMenuButton(
                        icon=ft.Icons.COLOR_LENS,
                        items=[
                            ft.PopupMenuItem(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.COLOR_LENS, color=self.colorOptions[k]),
                                    ft.Text(k)
                                ]),
                                on_click=lambda e, k=k: self.changeSeedColor(k)
                            )
                            for k in self.colorOptions.keys()
                        ],
                    ),
                    ft.Text("Color de App"),
                ],
                spacing=10,
                alignment=ft.MainAxisAlignment.START,
            ),
            margin=ft.margin.only(left=7),
        )

        # SWITCH THEME
        self.switchTheme = ft.Switch(label="Tema: Claro", on_change=self.toggleTheme)

        # WINDOWS
        self.screenManager = ScreenManager(self)
        self.dashboard = Dashboard(self)
        self.table = Table(self)

        # APP BAR
        self.appbar = ft.AppBar(
            elevation_on_scroll=0,
            bgcolor=ft.Colors.TRANSPARENT,
            actions=[
                ft.Container(
                    content=ft.IconButton(
                        icon=ft.Icons.MENU,
                        on_click=lambda e: self.page.open(self.endDrawer)
                    ),
                    margin=ft.margin.only(right=20),
                )
            ],
        )

        # NAVIGATION BAR
        self.navigationBar = ft.NavigationBar(
            destinations=[
                ft.NavigationBarDestination(
                    icon=ft.Icon(name=ft.Icons.SPACE_DASHBOARD_OUTLINED),
                    selected_icon=ft.Icon(name=ft.Icons.DASHBOARD),    
                    label="Dashboard 1",
                ),
                ft.NavigationBarDestination( 
                    icon=ft.Icon(name=ft.Icons.TABLE_ROWS_OUTLINED),
                    selected_icon=ft.Icon(name=ft.Icons.TABLE_ROWS), 
                    label="DashBoard 3",
                ),
            ],
            on_change=self.changeScreenBar, 
        )   
        self.buildDrawer()  
        self.screenManager.changeView(self.dashboard)

    # CHANGE SEED COLOR
    def changeSeedColor(self, selected):
        self.page.theme = ft.Theme(color_scheme_seed=self.colorOptions[selected])
        self.page.client_storage.set("remember/color", str(self.colorOptions[selected]))
        self.page.update()

    # TOGGLE THEME
    def toggleTheme(self, e):
        self.page.theme_mode = (ft.ThemeMode.DARK if self.page.theme_mode == ft.ThemeMode.LIGHT else ft.ThemeMode.LIGHT)
        self.page.client_storage.set("remember/theme", str(self.page.theme_mode))
        if self.page.theme_mode == ft.ThemeMode.DARK: self.switchTheme.label = "Tema: Oscuro"
        else: self.switchTheme.label = "Tema: Claro"
        self.page.update()       

    # BUILD
    def buildDrawer(self):
        account = ft.ExpansionTile(
            title=ft.Text(self.currentUserInfo["fullName"] or "Perfil"),
            leading=ft.Icon(ft.Icons.ACCOUNT_CIRCLE),
            controls=[
                self.colorSelector, 
                self.switchTheme
            ]
        )

        self.endDrawer = ft.NavigationDrawer(
            position=ft.NavigationDrawerPosition.END,
            controls=[
                account,
                ft.ListTile(
                    title=ft.Text("Dashboard"),
                    leading=ft.Icon(ft.Icons.DASHBOARD),
                    on_click=lambda e: self.changeScreenDrawer(0)
                ),
                ft.ListTile(
                    title=ft.Text("Tablas"),
                    leading=ft.Icon(ft.Icons.TABLE_ROWS),
                    on_click=lambda e: self.changeScreenDrawer(1)
                ),
                
            ],
        )

    # CHANGE SCREEN NAVIGATION DRAWER
    def changeScreenDrawer(self, screen):
        self.page.close(self.endDrawer)
        match screen:
            case 0:
                print("DASHBOARD SCREEN OPEN")
                self.screenManager.changeView(self.dashboard)
            case 1:
                print("TABLES SCREEN OPEN")
                self.screenManager.changeView(self.table)
           
            
    # CHANGE SCREEN NAVIGATION BAR
    def changeScreenBar(self, screen):
        match screen.control.selected_index:
            case 0:
                print("DASHBOARD SCREEN OPEN")
                self.screenManager.changeView(self.dashboard)
            case 1:
                print("TABLES SCREEN OPEN")
                self.screenManager.changeView(self.table)

# ------------------------ RUN MAIN APP -------------------------
if __name__ == "__main__":
    ft.app(target=App, assets_dir="resources")


