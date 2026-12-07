import socket

HOST = '0.0.0.0'
PORT = 5000

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind((HOST, PORT))
    s.listen()
    print(f"Servidor escuchando en el puerto {PORT}...")
    
    while True:
        conn, addr = s.accept()
        with conn:
            print(f"¡Conectado por {addr}!")
            data = conn.recv(1024)
            if data:
                print(f"Mensaje recibido: {data.decode('utf-8')}")
                respuesta = "¡Hola Cliente Ubuntu! Mensaje recibido."
                conn.sendall(respuesta.encode('utf-8'))
