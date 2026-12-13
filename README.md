
# 🔐 SecureChat – Secure Messaging Application

## Course Information

- **Course:** CPAN-226 – Network Programming
- **Institution:** Humber Polytechnic
- **Team Members:**
  - Inderjeet Singh Gharu
  - Abhinaas Singh

## 1. Project Overview

SecureChat is a secure client-server messaging application developed using Python. It allows multiple users to connect to a central server and exchange messages in real time.

The application uses TCP socket programming, multithreading, TLS encryption, SQLite database storage, and a graphical user interface to provide a secure and user-friendly messaging experience.

## 2. Project Objectives

- Establish reliable communication using TCP sockets.
- Support multiple clients simultaneously.
- Protect network communication using TLS encryption.
- Verify the server certificate.
- Store conversation history using SQLite.
- Provide a user-friendly graphical interface.
- Analyze encrypted network traffic using Wireshark.

## 3. Main Features

- Real-time messaging
- Multithreaded server
- Multiple client connections
- TLS 1.3 encryption
- Server certificate verification
- SQLite conversation storage
- Graphical user interface using Tkinter
- Command-line client
- Message timestamps
- User join and leave notifications
- Client disconnection handling

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| TCP Sockets | Network communication |
| Threading | Multiple client connections |
| SSL/TLS | Secure network communication |
| SQLite | Message storage |
| Tkinter | Graphical user interface |
| Wireshark | Network packet analysis |
| VS Code | Development environment |
| GitHub | Version control |

## 5. System Architecture

The application follows a centralized client-server architecture. Multiple clients connect to the server using TCP port 5000. TLS protects communication between each client and the server.

The server receives messages, stores them in the SQLite database, and broadcasts them to connected clients.

```mermaid
flowchart TD
    A[Client 1] <-->|Encrypted TLS Connection| C[Multithreaded Server]
    B[Client 2] <-->|Encrypted TLS Connection| C
    C <-->|Store and Retrieve Messages| D[(SQLite Database)]
```

## 6. Project Structure

```text
SecureChat/
├── certificates/
├── documentation/
│   └── SecureChat_TLS_Filtered.pcapng
├── screenshots/
├── server.py
├── client.py
├── gui_client.py
├── database.py
├── generate_cert.py
├── requirements.txt
├── README.md
└── .gitignore
```

## 7. Installation and Setup

### Step 1: Create a Virtual Environment

```powershell
python -m venv .venv
```

### Step 2: Activate the Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```powershell
pip install -r requirements.txt
```

### Step 4: Generate Certificates

```powershell
python generate_cert.py
```

## 8. Running the Application

### Start the Server

Open the first terminal:

```powershell
python server.py
```

### Start the First GUI Client

Open the second terminal:

```powershell
python gui_client.py
```

Enter a username and click Connect.

### Start the Second GUI Client

Open the third terminal:

```powershell
python gui_client.py
```

Enter a different username and click Connect.

Both users can now exchange messages through the server.

### Run the Command-Line Client

```powershell
python client.py
```

### View Saved Conversation History

```powershell
python database.py
```

## 9. Network Configuration

| Parameter | Value |
|---|---|
| Server Address | 127.0.0.1 |
| Server Port | 5000 |
| Transport Protocol | TCP |
| Security Protocol | TLS 1.3 |
| Negotiated Cipher Suite | TLS_AES_256_GCM_SHA384 |
| Database | SQLite |

## 10. Security Implementation

SecureChat uses TLS to encrypt communication between the clients and the server. During testing, the application successfully established TLS 1.3 connections using the TLS_AES_256_GCM_SHA384 cipher suite.

The clients verify the server certificate before exchanging messages. This protects messages against unauthorized reading during network transmission.

Private certificate keys and local database files are excluded from version control using the .gitignore file.

## 11. Database Integration

SQLite is used to store conversation history locally on the server.

Each stored message contains:

- Message ID
- Sender name
- Message content
- Date and time

The database.py file allows saved conversation history to be displayed in the terminal.

## 12. Wireshark Network Analysis

Wireshark was used to capture and analyze network communication.

The following display filter was used:

```text
tcp.port == 5000
```

To display TLS traffic only:

```text
tcp.port == 5000 && tls
```

The capture demonstrated:

- TCP three-way handshake
- TLS Client Hello
- TLS Server Hello
- TLS 1.3 communication
- Encrypted application data

The filtered packet capture is available in:

[Wireshark Capture](documentation/SecureChat_TLS_Filtered.pcapng)

## 13. Testing Results

| Test Case | Result |
|---|---|
| Server startup | Passed |
| Client connection | Passed |
| Multiple client connections | Passed |
| Message transmission | Passed |
| Message reception | Passed |
| Server certificate verification | Passed |
| TLS encryption | Passed |
| SQLite message storage | Passed |
| Conversation history retrieval | Passed |
| GUI messaging | Passed |
| Client disconnection notification | Passed |
| Wireshark encrypted traffic analysis | Passed |

## 14. Project Screenshots

Project screenshots are available in the screenshots folder.

They demonstrate server execution, client communication, graphical user interface, database storage, client disconnection, and Wireshark network analysis.

## 15. Limitations

- Testing was performed on a local computer using the loopback address.
- Messages are encrypted during network transmission but are not encrypted end-to-end.
- Stored messages are not currently encrypted inside the SQLite database.
- The application does not provide password-based user authentication.

## 16. Future Improvements

- User registration and authentication
- Private messaging
- Group chat rooms
- File sharing
- Database encryption
- End-to-end encryption
- Online user list
- Remote network deployment

## 17. Conclusion

SecureChat demonstrates the practical implementation of network programming concepts using Python. The project combines TCP socket programming, multithreading, TLS encryption, database integration, and graphical user interface development.

Through testing and Wireshark analysis, we demonstrated successful client-server communication and encrypted network traffic.

---

Developed by Inderjeet Singh Gharu and Abhinaas Singh.

CPAN-226 – Network Programming | Humber Polytechnic
