# -------------------------- FUNCTIONS --------------------------
import flet as ft
class Functions(): 
# ------------------------- UI FUNCTIONS ------------------------
    # ------------------- CREATE INFO CARD ----------------------
    def infoCard(self, icon, label, value, date):
        return ft.Container(
            content=ft.Column([
                ft.Row([ft.Icon(icon), ft.Text(label, weight=ft.FontWeight.BOLD)]),
                ft.Text(value, size=20, weight=ft.FontWeight.BOLD),
                ft.Text(date, size=10, weight=ft.FontWeight.BOLD),
            ]),
            bgcolor=ft.Colors.SECONDARY_CONTAINER,
            padding=10,
            border_radius=10,
            expand=True
        )
    
    # ----------------------- TEXT FIELD ------------------------
    # WINDOW TEXTFIELD
    def windowTextField(self, text, prefixIcon, ui):
        textField = ft.TextField(
            label=text,
            border=ft.InputBorder.UNDERLINE,
            filled=True,
            expand=True,
            border_radius=10,
            border_color=ft.Colors.PRIMARY,
            focused_border_color=ft.Colors.PRIMARY,
            prefix_icon=ft.Icon(name=prefixIcon),
            suffix_icon=ft.IconButton(
                icon=ft.Icons.CLEAR,
                on_click=lambda e: self.clearTextField(e, textField, ui, True) 
            ),  
        )
        return textField
    
    # ------------------------- TABLE ---------------------------
    # SET DATA TABLE HEADER
    def dataTableHeader(self, text):
        return ft.Text(
            value=text,
            size=16,
            expand=True, 
        )

