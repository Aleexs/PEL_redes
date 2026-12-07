import socket
import time

HOST = '192.168.1.11'
PORT = 5000

for i in range(1, 11):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        
        mensaje = f"Mensaje de prueba {i}"
        
        inicio = time.perf_counter() 
        
        s.sendall(mensaje.encode('utf-8'))
        data = s.recv(1024)
        
        fin = time.perf_counter() 
        
        tiempo_ms = (fin - inicio) * 1000         
        print(f"Prueba {i}: Enviado '{mensaje}' | Respuesta: '{data.decode('utf-8')}' | Tiempo: {tiempo_ms:.2f} ms")
