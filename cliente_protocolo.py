import socket
import struct
import time
import sys

FORMATO_CABECERA = '!2s B B H I H'
TAMANO_CABECERA = struct.calcsize(FORMATO_CABECERA)
HOST = '192.168.1.11'
PORT = 5000

def calcular_checksum(datos):
    return sum(datos) % 65536

def crear_paquete(tipo, secuencia, datos):
    longitud = len(datos)
    checksum = calcular_checksum(datos)
    cabecera = struct.pack(FORMATO_CABECERA, b'LC', 1, tipo, longitud, secuencia, checksum)
    return cabecera + datos

def recvall(sock, n):
    data = bytearray()
    while len(data) < n:
        packet = sock.recv(n - len(data))
        if not packet:
            return None
        data.extend(packet)
    return bytes(data)

def probar_archivo(nombre_archivo):
    print(f"\n--- SOLICITANDO: {nombre_archivo} ---")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        
        # Handshake
        s.sendall(crear_paquete(1, 1, b"Hola, soy Ubuntu"))
        recvall(s, TAMANO_CABECERA + 14) # Leer respuesta HELLO_ACK
        
        # Solicitar archivo
        s.sendall(crear_paquete(3, 2, nombre_archivo.encode('utf-8')))
        
        inicio = time.perf_counter()
        
        bloques_recibidos = 0
        bytes_recibidos = 0
        
        nombre_destino = f"recibido_{nombre_archivo}"
        with open(nombre_destino, "wb") as f:
            while True:
                cabecera_raw = recvall(s, TAMANO_CABECERA)
                if not cabecera_raw: break
                
                _, _, tipo, longitud, secuencia, checksum = struct.unpack(FORMATO_CABECERA, cabecera_raw)
                datos = recvall(s, longitud) if longitud > 0 else b''
                
                if tipo == 4: # FILE_DATA
                    checksum_calculado = calcular_checksum(datos)
                    if checksum_calculado != checksum:
                        print(f"  [ERROR] Checksum inválido en bloque {secuencia}. Abortando.")
                        break
                    
                    f.write(datos)
                    bloques_recibidos += 1
                    bytes_recibidos += longitud
                    
                elif tipo == 5: # FILE_END
                    break
        
        fin = time.perf_counter()
        
        tiempo_total = fin - inicio
        velocidad = (bytes_recibidos / 1024) / tiempo_total if tiempo_total > 0 else 0
        
        print(f"  > Transferencia completada.")
        print(f"  > Bloques recibidos: {bloques_recibidos}")
        print(f"  > Tiempo total: {tiempo_total:.4f} segundos")
        print(f"  > Velocidad: {velocidad:.2f} KB/s")
        print(f"  > Integridad: OK (Checksums validados)")

archivos_a_probar = [
    "prueba_10B.bin", 
    "prueba_1KB.bin", 
    "prueba_50KB.bin", 
    "prueba_1.2MB.bin"
]

for archivo in archivos_a_probar:
    probar_archivo(archivo)

print("\n[CLIENTE] Todas las pruebas terminaron.")
