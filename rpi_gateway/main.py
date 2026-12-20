# --- CONFIGURACIÓN DE PINES ---
# Pin LoRa (SX127x)       Pin Raspberry Pi (Físico)
# VCC                     3.3V (Pin 1 o 17)        
# GND                     Ground (Pin 6, 9, etc.)
# SCK                     Pin 23 (GPIO 11)
# MISO                    Pin 21 (GPIO 9)
# MOSI                    Pin 19 (GPIO 10)
# NSS (CS)                Pin 24 (GPIO 8)
# RESET                   Pin 22 (GPIO 25)
# DIO0                    Pin 7 (GPIO 4)

# ******************** LIBRERÍAS ********************
import httpx
import spidev
import time
from gpiozero import OutputDevice
import threading
import socket
import struct
import sqlite3
import datetime
import os
from dotenv import load_dotenv

load_dotenv()
API_URL = os.environ["API_URL"]     # Dirección base de la API, definida en .env
LOCAL_DATABASE = "local_buffer.db"

# ******************** VARIABLES ********************
_RegOpMode = 0x01
_RegPaConfig = 0x09
_RegModemConfig1 = 0x1D
_RegModemConfig2 = 0x1E
_FifoTxBaseAddr = 0x0E
_FifoRxBaseAddr = 0x0F
_RegIrqFlags = 0x12
_RegFifoAddrPtr = 0x0D
_RegFifo = 0x00
_RegPayloadLength = 0x22
_RegRxNbBytes = 0x13

BIT6 = 0x40
BIT3 = 0x08
MASK_PAYLOAD_CRC_ERROR = 0x20 # Bit 5: Error de CRC

RASPBERRY_PI = 0x00
MSP430 = 0x01
ESP8266 = 0x02

IDS = {
    "HUM-SOIL": 0,
    "TEMP(BME280)": 1,
    "HUM(BME280)": 2,
    "PRES(BME280)": 3,
    "WATER": 4,
    "LDR": 5,
    "TEMP(DS18B20)": 6,

}

LORA_RESET = OutputDevice(25, active_high=False, initial_value=False)   # Reset en GPIO 25

# ******************** CONFIGURAICÓN SPI ********************
spi = spidev.SpiDev()
spi.open(0, 0)  
spi.max_speed_hz = 500000

# ******************** ESCRITURA DEL LORA ********************
def WRITE_LORA(REG, VALUE):
    # MSB HIGH para escritura
    spi.xfer2([REG | 0x80, VALUE])

# ******************** LECTURA DEL LORA ********************
def READ_LORA(REG):
    # MSB LOW para lectura
    data = spi.xfer2([REG & 0x7F, 0x00])
    return data[1]

# ******************** CONFIGURACIÓN DB ********************
def INIT_DATABASE():
    try:
        conn = sqlite3.connect(LOCAL_DATABASE)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS backup_readings (
                id_local INTEGER PRIMARY KEY AUTOINCREMENT,
                id_sensor_reading INTEGER,
                reading_value REAL,
                reading_timestamp TEXT,
                send INTEGER DEFAULT 0
            )
        ''')
        conn.commit()
        conn.close()
    except sqlite3.Error as e:
        print(f"Error inicializando SQLite: {e}")

# ******************** CONFIGURACIÓN LORA ********************
def LORA_INIT():
    LORA_RESET.on()    
    time.sleep(0.02)
    LORA_RESET.off() 
    time.sleep(0.02)
    WRITE_LORA(_RegOpMode, 0x80) # Lora + Sleep
    time.sleep(0.01)
    WRITE_LORA(_RegOpMode, 0x81) # LoRa + Standby
    # Frecuencia 434 MHz
    WRITE_LORA(0x06, 0x6C)  # RegFrfMsb
    WRITE_LORA(0x07, 0x80)  # RegFrfMid 
    WRITE_LORA(0x08, 0x00)  # RegFrfLsb
    WRITE_LORA(_RegPaConfig, 0x8F)  # PA_BOOST, 17 dBm
    WRITE_LORA(_RegModemConfig1, 0x72) # BW=125kHz, CR=4/5
    WRITE_LORA(_RegModemConfig2, 0x74) # SF=7, CRC Activo
    WRITE_LORA(_FifoTxBaseAddr, _RegFifo) # Escribe la dirección base en el bufer FIFO
    WRITE_LORA(_FifoRxBaseAddr, _RegFifo) # Lee la dirección base en el bufer FIFO
    return True

# ******************** LORA RECEPCIÓN ********************
def LORA_RX():
    WRITE_LORA(_RegOpMode, 0x85) # Modo RX CONTINUO 
    try:
        while True:
            IRQ_FLAGS = READ_LORA(_RegIrqFlags) # Leer RegIrqFlags
            if IRQ_FLAGS & BIT6:
                if IRQ_FLAGS & MASK_PAYLOAD_CRC_ERROR:  # Verificar si el paquete es basura
                    WRITE_LORA(_RegIrqFlags, 0xFF) # Limpiar banderas y seguir
                    continue
                CURRENT_ADDR = READ_LORA(0x10) # RegFifoRxCurrentAddr
                WRITE_LORA(0x0D, CURRENT_ADDR)
                # Leer longitud y extraer datos
                LENGTH = READ_LORA(_RegRxNbBytes)
                BUFFER = []
                for _ in range(LENGTH):
                    BUFFER.append(READ_LORA(_RegFifo))
                
                if len(BUFFER) >= 3:
                    ORIGIN = BUFFER[0]
                    DESTINATION = BUFFER[1]
                    TYPE_OF_COMMAND = BUFFER[2]

                    if DESTINATION == RASPBERRY_PI: 
                        if ORIGIN == MSP430: 
                            if TYPE_OF_COMMAND in [0x00, 0x01]:
                                PROCESS_DATA_MSP(BUFFER)        
                            else:
                                PROCESS_SPECIFIC_DATA(BUFFER) 
                        if ORIGIN == ESP8266:   
                            if TYPE_OF_COMMAND == 0x0F:
                                PROCESS_DATA_ESP(BUFFER)        
                            else:
                                PROCESS_SPECIFIC_DATA(BUFFER)
                            
                WRITE_LORA(0x12, 0xFF) # Limpiar banderas

            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\nSaliendo...")
        WRITE_LORA(_RegOpMode, 0x80) 

# ******************** LORA TRANSMISIÓN ********************
def LORA_TX(COMMAND_BYTE, DESTINATION):
    WRITE_LORA(_RegOpMode, 0x81)    # LoRa + Standby
    WRITE_LORA(_RegIrqFlags, 0xFF)  # Limpiar banderas 
    WRITE_LORA(_RegFifoAddrPtr, 0x00)   # Poner el puntero de escritura al inicio del FIFO
    WRITE_LORA(_RegFifo, RASPBERRY_PI)  # Cargamos el byte de origen en el FIFO
    WRITE_LORA(_RegFifo, DESTINATION)   # Cargar el byte del destino en el FIFO
    WRITE_LORA(_RegFifo, COMMAND_BYTE)  # Cargar el byte del comando en el FIFO
    WRITE_LORA(_RegPayloadLength, 3)    # Tamaño del payload de 3 bytes
    
    WRITE_LORA(_RegOpMode, 0x83)    # LoRa + TX     
    print(f"Enviando comando {hex(COMMAND_BYTE)} al nodo {DESTINATION}")

    # Esperar transmisión (TxDone flag = bit 3)
    timeout = 0
    while not (READ_LORA(_RegIrqFlags) & BIT3):
        time.sleep(0.01)
        timeout += 1
        if timeout > 100: break 

    WRITE_LORA(_RegIrqFlags, BIT3)  # Limpiar solo bandera TxDone
    WRITE_LORA(_RegOpMode, 0x85)    # Modo RX CONTINUO 

# ******************** SUBIR AL SERVIDOR ********************
def POST_TO_SERVER(sensorID, value, typeOfInsert):
    payload = {
        "id": sensorID,
        "value": float(value)
    }
    try:
        with httpx.Client(timeout=5.0) as client: 
            if typeOfInsert: response = client.post(f"{API_URL}/readings", json=payload)
            else: response = client.post(f"{API_URL}/readings/current", json=payload)
            if 200 <= response.status_code < 300:
                print(f"ID {sensorID} enviado: OK")
                if typeOfInsert: SYNC_DATABASE()
            else:
                print(f"Error en ID {sensorID}: {response.status_code}")
                if typeOfInsert:
                    currentTime = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    SAVE_SQLITE(sensorID, value, currentTime)
    except httpx.RequestError as e:
        print(f"CONNECTION ERROR en ID {sensorID}: {e}")
        if typeOfInsert:
            currentTime = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            SAVE_SQLITE(sensorID, value, currentTime)

def SYNC_DATABASE():
    conn = sqlite3.connect(LOCAL_DATABASE)
    cursor = conn.cursor()

    cursor.execute("SELECT id_local, id_sensor_reading, reading_value, reading_timestamp FROM backup_readings WHERE send = 0")
    pending = cursor.fetchall()

    for row in pending:
        idLocal, idSensorReading, readingValue, readingTimestamp = row
        pendingPayload = {
            "id": idSensorReading,
            "value": float(readingValue),
            "timestamp": readingTimestamp 
        }
        try:
            pendingResponse = httpx.post(f"{API_URL}/readings", json=pendingPayload, timeout=5)
            if 200 <= pendingResponse.status_code < 300:
                cursor.execute("UPDATE backup_readings SET send = 1 WHERE id_local = ?", (idLocal,))
                conn.commit()
        except:
            break 
            
    cursor.execute("DELETE FROM backup_readings WHERE send = 1")
    conn.commit()
    conn.close()

def SAVE_SQLITE(sensorID, value, currentTime):
    try:
        conn = sqlite3.connect(LOCAL_DATABASE)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO backup_readings (id_sensor_reading, reading_value, reading_timestamp, send) 
            VALUES (?, ?, ?, 0)
        ''', (sensorID, value, currentTime))
        conn.commit()   
    except sqlite3.Error as e:
        print(f"Error crítico guardando en SQLite: {e}")
    finally:
        if conn:
            conn.close()

# ******************** PROCESAR INFORMACIÓN COMPLETA ********************
def PROCESS_DATA_MSP(RAW_DATA):
    RAW_LDR = (RAW_DATA[3] << 8) | RAW_DATA[4]
    RAW_SOIL_HUMIDITY = (RAW_DATA[5] << 8) | RAW_DATA[6]
    TEMPERATURE = (RAW_DATA[7] << 24) | (RAW_DATA[8] << 16) | (RAW_DATA[9] << 8) | RAW_DATA[10]
    HUMIDITY = (RAW_DATA[11] << 24) | (RAW_DATA[12] << 16) | (RAW_DATA[13] << 8) | RAW_DATA[14]
    PRESSURE = (RAW_DATA[15] << 24) | (RAW_DATA[16] << 16) | (RAW_DATA[17] << 8) | RAW_DATA[18]
    WATER_LEVEL = RAW_DATA[19]
    
    LDR = (RAW_LDR * 100.0)/4095.0
    SECO, HUMEDO = 3500.0, 1000.0
    SOIL_HUMIDITY = (RAW_SOIL_HUMIDITY - SECO) * 100.0 / (HUMEDO - SECO)
    SOIL_HUMIDITY = max(0, min(100, SOIL_HUMIDITY))

    print("\n" + "="*30)
    print(f"Luz solar: {LDR:.1f}%")
    print(f"Humedad de suelo: {SOIL_HUMIDITY:.1f}%")
    print(f"Temperatura: {TEMPERATURE/100.0:.2f}°C")
    print(f"Humedad: {HUMIDITY/1024.0:.2f}%")
    print(f"Presión: {((PRESSURE/256)/100):.2f} hPa") 
    print(f"Nivel Agua: {'Normal' if WATER_LEVEL == 1 else 'Bajo'}")

    print("="*30)

    TYPE_OF_INSERT = (RAW_DATA[2] == 0x00) 
    POST_TO_SERVER(IDS["HUM-SOIL"], SOIL_HUMIDITY, TYPE_OF_INSERT)
    POST_TO_SERVER(IDS["TEMP(BME280)"], TEMPERATURE/100.0, TYPE_OF_INSERT)
    POST_TO_SERVER(IDS["HUM(BME280)"], HUMIDITY/1024.0, TYPE_OF_INSERT)
    POST_TO_SERVER(IDS["PRES(BME280)"], (PRESSURE/256)/100, TYPE_OF_INSERT)
    POST_TO_SERVER(IDS["WATER"], WATER_LEVEL, TYPE_OF_INSERT)
    POST_TO_SERVER(IDS["LDR"], LDR, TYPE_OF_INSERT)
    
def PROCESS_DATA_ESP(RAW_DATA):
    RAW_TEMPERATURE = bytes(RAW_DATA[3:7])
    TEMPERATURE = struct.unpack('f', RAW_TEMPERATURE)[0]
    print("\n" + "="*30)
    print(f"Temperatura DS18B20: {TEMPERATURE:.2f}°C")
    print("="*30)
    POST_TO_SERVER(IDS["TEMP(DS18B20)"], TEMPERATURE, True)

# ******************** PROCESAR INFORMACIÓN ESPECÍFICA ********************
def PROCESS_SPECIFIC_DATA(BUFFER):
    if not BUFFER: return
    
    ID = BUFFER[2] 
    match ID:
        case 0x02: # LDR 
            RAW_VALUE = (BUFFER[3] << 8) | BUFFER[4]
            LDR = (RAW_VALUE * 100.0) / 4095.0
            print("\n" + "="*30)
            print(f"Luz solar: {LDR:.1f}%")
            print("="*30)
            POST_TO_SERVER(IDS["LDR"], LDR, False)

        case 0x03: # Sensor de humedad de suelo
            RAW_VALUE = (BUFFER[3] << 8) | BUFFER[4]
            SECO, HUMEDO = 3500.0, 1000.0
            SOIL_HUMIDITY = (RAW_VALUE - SECO) * 100.0 / (HUMEDO - SECO)
            SOIL_HUMIDITY = max(0, min(100, SOIL_HUMIDITY))
            print("\n" + "="*30)
            print(f"Humedad de suelo: {SOIL_HUMIDITY:.1f}%")
            print("="*30)
            POST_TO_SERVER(IDS["HUM-SOIL"], SOIL_HUMIDITY, False)

        case 0x04: # Temperatura 
            RAW_VALUE = (BUFFER[3] << 24) | (BUFFER[4] << 16) | (BUFFER[5] << 8) | BUFFER[6]
            print("\n" + "="*30)
            print(f"Temperatura: {RAW_VALUE/100.0:.2f}°C")
            print("="*30)
            POST_TO_SERVER(IDS["TEMP(BME280)"], RAW_VALUE/100.0, False)

        case 0x05: # Humedad
            RAW_VALUE = (BUFFER[3] << 24) | (BUFFER[4] << 16) | (BUFFER[5] << 8) | BUFFER[6]
            print("\n" + "="*30)
            print(f"Humedad: {RAW_VALUE/1024.0:.2f}%")
            print("="*30)
            POST_TO_SERVER(IDS["HUM(BME280)"], RAW_VALUE/1024.0, False)
        
        case 0x06: # Presión 
            RAW_VALUE = (BUFFER[3] << 24) | (BUFFER[4] << 16) | (BUFFER[5] << 8) | BUFFER[6]
            print("\n" + "="*30)
            print(f"Presión: {((RAW_VALUE/256)/100):.2f} hPa")
            print("="*30)
            POST_TO_SERVER(IDS["PRES(BME280)"], (RAW_VALUE/256)/100, False)

        case 0x07: # Nivel de agua
            print("\n" + "="*30)
            print(f"Nivel Agua: {'Normal' if BUFFER[3] == 1 else 'Bajo'}")
            print("="*30)
            POST_TO_SERVER(IDS["WATER"], BUFFER[3], False)

        case 0x08: # Temperatura DS18B20
            RAW_VALUE = bytes(BUFFER[3:7])
            TEMPERATURE = struct.unpack('f', RAW_VALUE)[0]
            print("\n" + "="*30)
            print(f"Temperatura DS18B20: {TEMPERATURE:.2f}°C")
            print("="*30)
            POST_TO_SERVER(IDS["TEMP(DS18B20)"], TEMPERATURE, False)

        case _:
            print(f"\n[!] Paquete desconocido o corrupto (ID: {hex(ID)}, Longitud: {len(BUFFER)})")
    
# ******************** ESPERA A RECIBIR COMANDOS ********************    
def COMMAND_WAIT():
    UDP_IP = "0.0.0.0" 
    UDP_PORT = 5005
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((UDP_IP, UDP_PORT))
    
    while True:
        DATA, ADDR = sock.recvfrom(1024) 
        try:
            COMMAND = int(DATA.decode())
            print(f"Red: Recibido comando {COMMAND} desde {ADDR}")
            if COMMAND == 0:
                LORA_TX(COMMAND, MSP430)
                time.sleep(3)
                LORA_TX(COMMAND, ESP8266)
            elif 1 <= COMMAND <= 6:
                LORA_TX(COMMAND, MSP430)
            elif 7 <= COMMAND <= 13: 
                LORA_TX(COMMAND, ESP8266)
                        
        except Exception as e:
            print(f"Error en comando de red: {e}")    
   

def MENU_COMANDOS():
    while True:
        
        opcion = input("Escribe el número del comando y presiona Enter: ")
        
        try:
            cmd = int(opcion)
            if cmd == 0:
                LORA_TX(cmd, MSP430)
                time.sleep(3)
                LORA_TX(cmd, ESP8266)
            elif 1 <= cmd <= 6:
                LORA_TX(cmd, MSP430)
            elif 7 <= cmd <= 13: 
                LORA_TX(cmd, ESP8266)
        except ValueError:
            print("Por favor, introduce un número.")


# ******************** MAIN ********************
if __name__ == "__main__":
    INIT_DATABASE()
    
    if LORA_INIT():
        #threading.Thread(target=MENU_COMANDOS, daemon=True).start()
       
        threading.Thread(target=COMMAND_WAIT, daemon=True).start()
        
        LORA_RX()