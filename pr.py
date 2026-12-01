import pyodbc
import sys

print("--- INICIANDO TEST DE CONEXIÓN ---")

# 1. Comprobar Drivers
drivers = [d for d in pyodbc.drivers() if "Oracle" in d]
if not drivers:
    print("❌ ERROR: No se detecta ningún driver ODBC de Oracle.")
    print("   ¿Has instalado el Instant Client y configurado /etc/odbcinst.ini?")
    sys.exit()
else:
    print(f"✅ Driver encontrado: {drivers[0]}")

# 2. Intentar conectar
print("⏳ Intentando conectar a oracle0.ugr.es (esto puede tardar)...")

try:
    # SUSTITUYE AQUÍ TU USUARIO/CLAVE
    usuario = 'x8004488'
    clave = 'x8004488'

    conn_str = (
        f'DRIVER={{{drivers[0]}}};'
        f'DBQ=//oracle0.ugr.es:1521/practbd;'
        f'UID={usuario};'
        f'PWD={clave};'
    )

    conn = pyodbc.connect(conn_str, timeout=10) # Timeout de 10 segundos
    print("✅ ¡ÉXITO! Conexión establecida.")
    conn.close()

except pyodbc.Error as e:
    print("\n❌ FALLO DE CONEXIÓN:")
    print(e)
    print("\nPOSIBLES CAUSAS:")
    print("1. No estás conectado a la VPN de la UGR.")
    print("2. Tu usuario/contraseña son incorrectos.")
    print("3. Faltan librerías de sistema (libaio).")
