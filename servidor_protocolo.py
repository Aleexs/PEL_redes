import socket
import struct
import os

FORMATO_CABECERA = '!2s B B H I H'
TAMANO_CABECERA = struct.calcsize(FORMATO_CABECERA)
HOST = '0.0.0.0'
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

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind((HOST, PORT))
    s.listen()
    print(f"[SERVIDOR] Escuchando en el puerto {PORT}...")
    
    while True:
        conn, addr = s.accept()
        with conn:
            print(f"\n[SERVIDOR] Conectado por {addr}")
            
            cabecera_raw = recvall(conn, TAMANO_CABECERA)
            if not cabecera_raw: continue
            
            _, _, tipo, longitud, secuencia, checksum = struct.unpack(FORMATO_CABECERA, cabecera_raw)
            datos = recvall(conn, longitud) if longitud > 0 else b''
            
            if tipo == 1: # HELLO
                print(f"[SERVIDOR] Handshake recibido.")
                conn.sendall(crear_paquete(2, 1, b"Servidor listo"))
                
                cabecera_raw = recvall(conn, TAMANO_CABECERA)
                if not cabecera_raw: continue
                
                _, _, tipo, longitud, secuencia, _ = struct.unpack(FORMATO_CABECERA, cabecera_raw)
                nombre_archivo = recvall(conn, longitud).decode('utf-8')
                print(f"[SERVIDOR] El cliente solicita: '{nombre_archivo}'")
                
                if os.path.exists(nombre_archivo):
                    with open(nombre_archivo, 'rb') as f:
                        num_bloque = 1
                        while True:
                            bloque = f.read(1024)
                            if not bloque:
                                break
                            conn.sendall(crear_paquete(4, num_bloque, bloque))
                            num_bloque += 1
                    
                    conn.sendall(crear_paquete(5, num_bloque, b"FIN"))
                    print(f"[SERVIDOR] Archivo '{nombre_archivo}' enviado con éxito.")
                else:
                     print("[SERVIDOR] Error: El archivo no existe.")
