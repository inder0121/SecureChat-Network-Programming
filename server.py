
# Project: SecureChat - Secure Messaging Application
# Course: CPAN-226 Network Programming
# Group Members:
# Inderjeet Singh Gharu
# Abhinaas Singh
# Module: Multithreaded TLS Server with SQLite
# Assigned to: Inderjeet Singh Gharu

import socket
import ssl
import threading
import queue
import sqlite3
from pathlib import Path
from database import initialize_database, save_message

HOST = "127.0.0.1"
PORT = 5000

CERT_DIR = Path(__file__).resolve().parent / "certificates"

clients = {}
clients_lock = threading.Lock()


def broadcast(message):
    print(message)

    with clients_lock:
        for outbox in clients.values():
            outbox.put(message)


def handle_client(client, address, context):

    username = None
    outbox = queue.Queue()

    try:
        with client:
            client.settimeout(10)

            with context.wrap_socket(
                client, server_side=True
            ) as secure_client:

                print(f"[CONNECTED] {address}")
                print(f"[TLS] {secure_client.version()}")
                print(f"[CIPHER] {secure_client.cipher()[0]}")

                secure_client.settimeout(0.2)
                buffer = b""

                while True:

                    # Send queued messages
                    while not outbox.empty():
                        message = outbox.get_nowait()
                        secure_client.sendall(
                            (message + "\n").encode("utf-8")
                        )

                    # Receive incoming messages
                    try:
                        data = secure_client.recv(4096)
                    except socket.timeout:
                        continue

                    if not data:
                        break

                    buffer += data

                    if len(buffer) > 65536:
                        break

                    while b"\n" in buffer:
                        line, buffer = buffer.split(b"\n", 1)
                        message = line.decode("utf-8").strip()

                        if not message:
                            continue

                        if username is None:
                            username = message[:50]

                            with clients_lock:
                                clients[secure_client] = outbox

                            broadcast(
                                f"[SYSTEM] {username} joined the chat."
                            )

                        elif message.lower() == "exit":
                            return

                        else:
                            # Save message into SQLite
                            try:
                                timestamp = save_message(
                                    username, message
                                )
                            except sqlite3.Error as error:
                                print(f"[DATABASE ERROR] {error}")
                                outbox.put(
                                    "[SYSTEM] Message could not be saved."
                                )
                                continue

                            # Broadcast saved message
                            broadcast(
                                f"[{timestamp}] {username}: {message}"
                            )

    except (ssl.SSLError, OSError, UnicodeError) as error:
        print(f"[CONNECTION ERROR] {error}")

    finally:
        with clients_lock:
            for connection in list(clients):
                if clients[connection] is outbox:
                    del clients[connection]

        if username:
            broadcast(
                f"[SYSTEM] {username} left the chat."
            )

        print(f"[DISCONNECTED] {address}")


def start_server():

    # Initialize SQLite database
    initialize_database()

    # Configure TLS encryption
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version = ssl.TLSVersion.TLSv1_2

    context.load_cert_chain(
        certfile=str(CERT_DIR / "server.crt"),
        keyfile=str(CERT_DIR / "server.key")
    )

    with socket.socket(
        socket.AF_INET, socket.SOCK_STREAM
    ) as server:

        server.setsockopt(
            socket.SOL_SOCKET, socket.SO_REUSEADDR, 1
        )

        server.bind((HOST, PORT))
        server.listen(10)

        print("=" * 50)
        print("     SECURECHAT - MULTITHREADED SERVER")
        print("=" * 50)
        print(f"Server: {HOST}:{PORT}")
        print("TLS encryption enabled.")
        print("Multithreading enabled.")
        print("SQLite database enabled.")
        print("Waiting for clients...")
        print("=" * 50)

        while True:
            client, address = server.accept()

            thread = threading.Thread(
                target=handle_client,
                args=(client, address, context),
                daemon=True
            )

            thread.start()


if __name__ == "__main__":
    try:
        start_server()
    except KeyboardInterrupt:
        print("\nSecureChat server stopped.")
