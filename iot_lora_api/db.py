# ---------------------------------------------------------------
# ********************* DATA BASE CONNECTION ********************
# ---------------------------------------------------------------
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

def getConnection():
    try:
        conn = psycopg2.connect(
            host=os.environ["DB_HOST"],
            database=os.getenv("DB_NAME", "IoT_LoRa_project"),
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            port=os.getenv("DB_PORT", "5432")
        )
        return conn
    except KeyError as e:
        print(f"Falta la variable de entorno {e}. Revisa el archivo .env")
        return None
    except psycopg2.Error as e:
        print(f"Error al conectar con la base de datos: {e}")
        return None