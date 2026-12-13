
# Project: SecureChat - Secure Messaging Application
# Course: CPAN-226 Network Programming
# Group Members:
# Inderjeet Singh Gharu
# Abhinaas Singh
# Module: Multithreaded TLS Client
# Assigned to: Abhinaas Singh

import socket
import ssl
import threading
import queue
from pathlib import Path

HOST = "127.0.0.1"
PORT = 5000

CERT_DIR = Path(__file__).resolve().parent / "certificates"


def read_input(outbox):

    while True:
        try:
            message = input("You: ").strip()
        except EOFError:
            message = "exit"

        if message:
            outbox.put(message)

        if message.lower() == "exit":
            break


def start_client():

    username = input("Enter your name: ").strip()

    if not username:
        print("Username cannot be empty.")
        return

    context = ssl.create_default_context(
        cafile=str(CERT_DIR / "server.crt")
    )

    context.minimum_version = ssl.TLSVersion.TLSv1_2

    outbox = queue.Queue()

    try:
        with socket.create_connection((HOST, PORT)) as client:

            with context.wrap_socket(
                client, server_hostname=HOST
            ) as secure_client:

                print("=" * 50)
                print("       SECURECHAT - GROUP CHAT")
                print("=" * 50)
                print(f"Welcome, {username}!")
                print("Secure connection established.")
                print("Server certificate verified.")
                print(f"TLS Version: {secure_client.version()}")
                print(f"Cipher: {secure_client.cipher()[0]}")
                print("Type 'exit' to disconnect.")
                print("=" * 50)

                secure_client.sendall(
                    (username + "\n").encode("utf-8")
                )

                secure_client.settimeout(0.2)

                input_thread = threading.Thread(
                    target=read_input,
                    args=(outbox,),
                    daemon=True
                )

                input_thread.start()

                buffer = b""

                while True:

                    while not outbox.empty():
                        message = outbox.get_nowait()

                        secure_client.sendall(
                            (message + "\n").encode("utf-8")
                        )

                        if message.lower() == "exit":
                            print("Disconnected securely.")
                            return

                    try:
                        data = secure_client.recv(4096)
                    except socket.timeout:
                        continue

                    if not data:
                        print("Server disconnected.")
                        return

                    buffer += data

                    while b"\n" in buffer:
                        line, buffer = buffer.split(b"\n", 1)
                        print("\n" + line.decode("utf-8"))


    except ssl.SSLError as error:
        print(f"TLS error: {error}")

    except OSError as error:
        print(f"Connection error: {error}")

    except KeyboardInterrupt:
        print("\nClient stopped.")


if __name__ == "__main__":
    start_client()
