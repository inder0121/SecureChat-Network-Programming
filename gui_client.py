
# Project: SecureChat - Secure Messaging Application
# Course: CPAN-226 Network Programming
# Group Members:
# Inderjeet Singh Gharu
# Abhinaas Singh
# Module: Graphical User Interface

import socket
import ssl
import threading
import queue
import tkinter as tk
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText
from pathlib import Path

HOST = "127.0.0.1"
PORT = 5000

CERT_PATH = (
    Path(__file__).resolve().parent
    / "certificates" / "server.crt"
)

BG = "#111827"
PANEL = "#1e293b"
TEXT = "#f8fafc"
BLUE = "#0284c7"
GREEN = "#4ade80"
MUTED = "#94a3b8"


class SecureChatGUI:

    def __init__(self, root):

        self.root = root
        self.root.title("SecureChat - Secure Messaging")
        self.root.geometry("850x650")
        self.root.minsize(650, 500)
        self.root.configure(bg=BG)

        self.connected = False
        self.connecting = False
        self.incoming = queue.Queue()
        self.outgoing = queue.Queue()
        self.stop_event = threading.Event()

        self.build_interface()
        self.process_events()

        self.root.protocol(
            "WM_DELETE_WINDOW", self.close_window
        )

    def build_interface(self):

        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=25, pady=20)

        tk.Label(
            header,
            text="SecureChat",
            font=("Segoe UI", 28, "bold"),
            bg=BG,
            fg=TEXT
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Secure Messaging Application",
            font=("Segoe UI", 11),
            bg=BG,
            fg=MUTED
        ).pack(anchor="w")

        connection = tk.Frame(self.root, bg=BG)
        connection.pack(fill="x", padx=25, pady=5)

        tk.Label(
            connection,
            text="Username:",
            bg=BG,
            fg=TEXT,
            font=("Segoe UI", 11)
        ).pack(side="left")

        self.name_entry = tk.Entry(
            connection,
            bg=PANEL,
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat",
            font=("Segoe UI", 12)
        )
        self.name_entry.pack(
            side="left", fill="x",
            expand=True, padx=10, ipady=7
        )

        self.connect_button = tk.Button(
            connection,
            text="Connect",
            bg=BLUE,
            fg="white",
            relief="flat",
            command=self.connect
        )
        self.connect_button.pack(
            side="left", ipadx=12, ipady=5
        )

        self.disconnect_button = tk.Button(
            connection,
            text="Disconnect",
            bg="#dc2626",
            fg="white",
            relief="flat",
            state="disabled",
            command=self.disconnect
        )
        self.disconnect_button.pack(
            side="left", padx=(8, 0),
            ipadx=8, ipady=5
        )

        self.status = tk.Label(
            self.root,
            text="Status: Disconnected",
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 10)
        )
        self.status.pack(
            anchor="w", padx=25, pady=10
        )

        self.chat = ScrolledText(
            self.root,
            bg="#0b1220",
            fg=TEXT,
            font=("Segoe UI", 12),
            relief="flat",
            wrap="word",
            padx=15,
            pady=15,
            state="disabled"
        )
        self.chat.pack(
            fill="both", expand=True,
            padx=25, pady=5
        )

        self.chat.tag_config(
            "system", foreground=MUTED
        )
        self.chat.tag_config(
            "own", foreground="#38bdf8"
        )
        self.chat.tag_config(
            "other", foreground=TEXT
        )

        composer = tk.Frame(self.root, bg=BG)
        composer.pack(fill="x", padx=25, pady=15)

        self.message_entry = tk.Entry(
            composer,
            bg=PANEL,
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat",
            font=("Segoe UI", 12),
            state="disabled"
        )
        self.message_entry.pack(
            side="left", fill="x",
            expand=True, ipady=10
        )

        self.message_entry.bind(
            "<Return>", self.send_message
        )

        self.send_button = tk.Button(
            composer,
            text="Send",
            bg=BLUE,
            fg="white",
            relief="flat",
            font=("Segoe UI", 11, "bold"),
            state="disabled",
            command=self.send_message
        )
        self.send_button.pack(
            side="left", padx=(10, 0),
            ipadx=18, ipady=7
        )

        tk.Label(
            self.root,
            text=(
                "CPAN-226 Network Programming\n"
                "Inderjeet Singh Gharu & Abhinaas Singh"
            ),
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 9)
        ).pack(pady=(0, 15))

    def display_message(self, message):

        if message.startswith("[SYSTEM]"):
            tag = "system"
        elif f"] {getattr(self, 'username', '')}:" in message:
            tag = "own"
        else:
            tag = "other"

        self.chat.configure(state="normal")
        self.chat.insert("end", message + "\n\n", tag)
        self.chat.see("end")
        self.chat.configure(state="disabled")

    def connect(self):

        username = self.name_entry.get().strip()

        if not username or len(username) > 50:
            messagebox.showwarning(
                "Username",
                "Enter a name between 1 and 50 characters."
            )
            return

        if self.connected or self.connecting:
            return

        self.username = username
        self.connecting = True
        self.stop_event.clear()
        self.outgoing = queue.Queue()

        self.connect_button.configure(state="disabled")
        self.name_entry.configure(state="disabled")
        self.status.configure(
            text="Status: Connecting...", fg=MUTED
        )

        threading.Thread(
            target=self.network_worker,
            args=(username,),
            daemon=True
        ).start()

    def network_worker(self, username):

        try:
            context = ssl.create_default_context(
                cafile=str(CERT_PATH)
            )

            context.minimum_version = (
                ssl.TLSVersion.TLSv1_2
            )

            with socket.create_connection(
                (HOST, PORT), timeout=5
            ) as raw_socket:

                with context.wrap_socket(
                    raw_socket,
                    server_hostname=HOST
                ) as secure_socket:

                    secure_socket.sendall(
                        (username + "\n").encode("utf-8")
                    )

                    self.incoming.put((
                        "connected",
                        f"{secure_socket.version()} | "
                        f"{secure_socket.cipher()[0]}"
                    ))

                    secure_socket.settimeout(0.2)
                    buffer = b""

                    while not self.stop_event.is_set():

                        while not self.outgoing.empty():

                            message = (
                                self.outgoing.get_nowait()
                            )

                            secure_socket.sendall(
                                (message + "\n").encode(
                                    "utf-8"
                                )
                            )

                        try:
                            data = secure_socket.recv(4096)

                        except socket.timeout:
                            continue

                        if not data:
                            break

                        buffer += data

                        if len(buffer) > 65536:
                            raise ValueError(
                                "Message buffer limit exceeded"
                            )

                        while b"\n" in buffer:

                            line, buffer = buffer.split(
                                b"\n", 1
                            )

                            self.incoming.put((
                                "message",
                                line.decode("utf-8")
                            ))

        except (OSError, ValueError) as error:

            if not self.stop_event.is_set():
                self.incoming.put(("error", str(error)))

        finally:
            self.incoming.put(("disconnected", ""))

    def process_events(self):

        while True:

            try:
                event, value = self.incoming.get_nowait()

            except queue.Empty:
                break

            if event == "connected":

                self.connected = True
                self.connecting = False

                self.status.configure(
                    text=f"Secure connection: {value}",
                    fg=GREEN
                )

                self.disconnect_button.configure(
                    state="normal"
                )
                self.send_button.configure(state="normal")
                self.message_entry.configure(state="normal")
                self.message_entry.focus_set()

                self.display_message(
                    "[SYSTEM] Server certificate verified."
                )

            elif event == "message":
                self.display_message(value)

            elif event == "error":
                self.display_message(
                    f"[SYSTEM] Connection error: {value}"
                )

            elif event == "disconnected":

                self.connected = False
                self.connecting = False

                self.status.configure(
                    text="Status: Disconnected", fg=MUTED
                )

                self.connect_button.configure(
                    state="normal"
                )
                self.name_entry.configure(state="normal")
                self.disconnect_button.configure(
                    state="disabled"
                )
                self.send_button.configure(state="disabled")
                self.message_entry.configure(
                    state="disabled"
                )

                self.display_message(
                    "[SYSTEM] Disconnected from server."
                )

        self.root.after(100, self.process_events)

    def send_message(self, event=None):

        if not self.connected:
            return

        message = self.message_entry.get().strip()

        if not message:
            return

        if message.lower() == "exit":
            self.disconnect()
            return

        if len(message.encode("utf-8")) > 4096:
            messagebox.showwarning(
                "Message", "Message is too long."
            )
            return

        self.outgoing.put(message)
        self.message_entry.delete(0, "end")

    def disconnect(self):

        self.stop_event.set()

        self.send_button.configure(state="disabled")
        self.message_entry.configure(state="disabled")
        self.disconnect_button.configure(state="disabled")

        self.status.configure(
            text="Status: Disconnecting...", fg=MUTED
        )

    def close_window(self):

        self.stop_event.set()
        self.root.destroy()


if __name__ == "__main__":

    root = tk.Tk()
    app = SecureChatGUI(root)
    root.mainloop()
