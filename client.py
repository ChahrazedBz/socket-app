import socket
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext

HEADER = 64
PORT = 5050
SERVER = "192.168.56.1"
ADDR = (SERVER, PORT)
FORMAT = "utf-8"
DISCONNECT_MESSAGE = "!DISCONNECT"

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(ADDR)

nickname = ""


def send_message(msg):
    message = msg.encode(FORMAT)
    msg_length = len(message)
    send_length = str(msg_length).encode(FORMAT)
    send_length += b" " * (HEADER - len(send_length))
    client.send(send_length)
    client.send(message)


def receive():
    while True:
        try:
            msg = client.recv(2048).decode(FORMAT)
            if msg:
                display_message(msg)
        except:
            break


def display_message(msg):
    chat_display.config(state=tk.NORMAL)
    chat_display.insert(tk.END, f"{msg}\n")
    chat_display.config(state=tk.DISABLED)
    chat_display.yview(tk.END)


def on_send_button_click():
    msg = message_entry.get()
    if msg:
        if "@" in msg:
            send_message(f"{nickname}: {msg}")
        else:
            send_message(f"{nickname}: {msg}")
        message_entry.delete(0, tk.END)


def enter_nickname():
    global nickname
    nickname = nickname_entry.get()
    if nickname:
        nickname_frame.pack_forget()
        message_entry.focus()


window = tk.Tk()
window.title("Socket Chat")
window.geometry("600x400")


nickname_frame = tk.Frame(window)
nickname_frame.pack(pady=10)

nickname_label = tk.Label(
    nickname_frame, text="Enter your nickname:", font=("Helvetica", 12)
)
nickname_label.pack(side=tk.LEFT)

nickname_entry = tk.Entry(nickname_frame, width=20, font=("Helvetica", 12))
nickname_entry.pack(side=tk.LEFT, padx=(0, 10))

nickname_button = tk.Button(nickname_frame, text="Set Nickname", command=enter_nickname)
nickname_button.pack(side=tk.LEFT)


chat_frame = tk.Frame(window)
chat_frame.pack(pady=10, fill=tk.BOTH, expand=True)

chat_display = scrolledtext.ScrolledText(chat_frame, width=70, height=15, wrap=tk.WORD)
chat_display.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
chat_display.config(state=tk.DISABLED)


message_entry = tk.Entry(window, width=60, font=("Helvetica", 12))
message_entry.pack(padx=10, pady=10, side=tk.LEFT, expand=True)


send_button = tk.Button(
    window,
    text="Send",
    command=on_send_button_click,
    bg="#4CAF50",
    fg="white",
    font=("Helvetica", 12),
)
send_button.pack(padx=10, pady=10, side=tk.LEFT)


threading.Thread(target=receive, daemon=True).start()


window.mainloop()
  