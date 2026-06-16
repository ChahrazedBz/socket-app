import socket
import threading

HEADER = 64
PORT = 5050
SERVER = socket.gethostbyname(socket.gethostname())
ADDR = (SERVER, PORT)
FORMAT = "utf-8"
DISCONNECT_MESSAGE = "!DISCONNECT"

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(ADDR)

clients = {}  


def handle_client(conn, addr):
    print(f"[NEW CONNECTION] {addr} connected \n")

   
    nickname_length = conn.recv(HEADER).decode(FORMAT)
    nickname_length = int(nickname_length)
    nickname = conn.recv(nickname_length).decode(FORMAT)
    clients[conn] = nickname
    print(f"[INFO] {addr} is now known as {nickname}")

    connected = True
    while connected:
        try:
            msg_length = conn.recv(HEADER).decode(FORMAT)
            if msg_length:
                msg_length = int(msg_length)
                msg = conn.recv(msg_length).decode(FORMAT)

                if msg == DISCONNECT_MESSAGE:
                    connected = False
                    break

                print(f"[{nickname}] {msg}")

                
                if msg.startswith("@"):
                    split = msg.split(" ", 1)
                    if len(split) == 2:
                        target_nickname = split[0][1:]  
                        message = split[1]
                        found_user = False
                        for client_conn, nick in clients.items():
                            if nick == target_nickname:
                                try:
                                    full_message = f"[{nickname} -> you]: {message}"
                                    client_conn.send(full_message.encode(FORMAT))

                                   
                                    conn.send(
                                        f"[you -> {target_nickname}]: {message}".encode(FORMAT)
                                    )
                                    found_user = True
                                except:
                                    pass
                                break
                        if not found_user:
                            conn.send("User not found.".encode(FORMAT))
                    else:
                        conn.send("Invalid message format.".encode(FORMAT))
                else:
                    #  broadcast  le missage 
                    full_message = f"[{nickname}]: {msg}"
                    for client_conn in clients.keys():
                        if client_conn != conn:  # n envoyer pas ce message eu expediteur 
                            client_conn.send(full_message.encode(FORMAT))
                    
                    conn.send(f"[you]: {msg}".encode(FORMAT))
        except Exception as e:
            print(f"Error: {e}")
            break

    print(f"[DISCONNECTED] {addr} - {clients[conn]}")
    del clients[conn]
    conn.close()


def start():
    server.listen()
    print(f"[LISTENING] server is listening on {SERVER}")
    while True:
        conn, addr = server.accept()
        thread = threading.Thread(target=handle_client, args=(conn, addr))
        thread.start()
        print(f"[ACTIVE CONNECTIONS] {threading.active_count() - 1}")


print("[STARTING] server is starting....")
start()