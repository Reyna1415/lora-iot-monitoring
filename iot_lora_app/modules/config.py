# ------------------------- CONFIGURATION -------------------------
# Lee la configuración desde el archivo .env de la app
import os
from dotenv import load_dotenv

load_dotenv()
API_URL = os.environ["API_URL"]     # Dirección base de la API
RPI_IP = os.environ["RPI_IP"]       # IP de la Raspberry Pi (gateway)
RPI_UDP_PORT = 5005                 # Puerto UDP donde el gateway recibe comandos
