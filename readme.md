# UDP/TCP Chat Application - Phase 1

A comprehensive educational implementation of client-server chat applications using both UDP and TCP protocols. This project demonstrates fundamental socket programming concepts and protocol differences.
📋 Table Of Contents
Overview
Features
Requirements
Installation
Usage
Architecture
Protocol Comparison
Testing
Troubleshooting
Phase 2 Preparation
🎯 Overview
This project implements a multi-user chat application using both UDP (User Datagram Protocol) and TCP (Transmission Control Protocol). It serves as an educational tool for understanding:
Socket programming fundamentals
Protocol differences and trade-offs
Network communication patterns
Client-server architecture
Three Operational Modes
Both UDP and TCP implementations support three modes:
Chat Room Mode: Multi-user chat with message broadcasting
Echo Mode: Single-user mode with humorous echo responses
Data Checker Mode: Numeric analysis (even/odd, prime detection)
✨ Features
UDP Implementation
✅ Connectionless communication
✅ Single-threaded server (no threads needed)
✅ Client registry with address mapping
✅ Broadcast messaging
✅ Graceful shutdown handling
TCP Implementation
✅ Connection-oriented communication
✅ Multi-threaded server (one thread per client)
✅ Persistent connections
✅ Guaranteed delivery and ordering
✅ Proper connection termination
Common Features
✅ Username validation
✅ Timestamp logging
✅ Configurable settings
✅ Comprehensive error handling
✅ Educational comments throughout code
✅ Phase 2 (TLS) preparation
📦 Requirements
System Requirements
Python 3.7 or higher
Network connectivity (localhost or LAN)
Terminal/Command prompt
Python Packages
All required packages are part of Python's standard library:
socket - Network communication
threading - Multi-threading support
logging - Logging functionality
signal - Signal handling
datetime - Timestamp generation
No external packages required! ✨
🚀 Installation
1. Verify Python Installation

python --version
# or
python3 --version
Should show Python 3.7 or higher.
2. Project Structure

chat-application/
├── config.py           # Configuration constants
├── utils.py            # Shared utility functions
├── udp_server.py       # UDP server implementation
├── udp_client.py       # UDP client implementation
├── tcp_server.py       # TCP server implementation
├── tcp_client.py       # TCP client implementation
└── README.md           # This file
💻 Usage
UDP Chat Application
Starting the UDP Server

# Using default port (5000)
python udp_server.py

# Using custom port
python udp_server.py 5555
Starting UDP Clients

# Method 1: Command-line arguments
python udp_client.py localhost 5000 Alice
python udp_client.py localhost 5000 Bob

# Method 2: Interactive mode
python udp_client.py
# Then follow the prompts
TCP Chat Application
Starting the TCP Server

# Using default port (6000)
python tcp_server.py

# Using custom port
python tcp_server.py 6666
Starting TCP Clients

# Method 1: Command-line arguments
python tcp_client.py localhost 6000 Alice
python tcp_client.py localhost 6000 Bob

# Method 2: Interactive mode
python tcp_client.py
# Then follow the prompts
Testing Different Modes
Chat Room Mode (Multiple Users)
Start server
Connect 2+ clients with different usernames
Send messages - they'll be broadcast to all users
Echo Mode (Single User)
Start server
Connect only 1 client
Send messages - server echoes with humor
Data Checker Mode (Numeric Analysis)
Connect to server
Send numbers (e.g., "7", "42", "100")
Server analyzes and responds with properties
🏗️ Architecture
UDP Architecture

┌─────────────────┐
│   UDP Server    │
│  (Single Thread)│
│                 │
│  recvfrom() ────┼──── Datagram 1 (from Client A)
│     ↓           │
│  Process        │
│     ↓           │
│  sendto() ──────┼──── Response to Client A
│                 │
│  recvfrom() ────┼──── Datagram 2 (from Client B)
│     ↓           │
│  Process        │
│     ↓           │
│  sendto() ──────┼──── Response to Client B
└─────────────────┘
Key Points:
Single socket handles all clients
No connection state
Each datagram is independent
Simple, lightweight
TCP Architecture

┌─────────────────────────────────────┐
│          TCP Server                 │
│                                     │
│  Main Thread:                       │
│  ┌──────────────┐                  │
│  │ listen()     │                  │
│  │ accept() ────┼──┐               │
│  └──────────────┘  │               │
│                    │               │
│  Worker Threads:   │               │
│  ┌─────────────────▼──┐            │
│  │ Client 1 Handler   │            │
│  │ (Dedicated Socket) │            │
│  └────────────────────┘            │
│  ┌────────────────────┐            │
│  │ Client 2 Handler   │            │
│  │ (Dedicated Socket) │            │
│  └────────────────────┘            │
└─────────────────────────────────────┘
Key Points:
One listening socket + one socket per client
Each client handled in separate thread
Connection state maintained
More complex but reliable
🔄 Protocol Comparison
UDP (User Datagram Protocol)
Characteristics:
❌ No connection establishment
❌ No delivery guarantee
❌ No ordering guarantee
✅ Lower overhead
✅ Faster (no handshakes)
✅ Simpler implementation
Best For:
Real-time applications (gaming, VoIP)
Streaming media
DNS queries
Applications where speed > reliability
Code Example:

# UDP Socket Creation
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((host, port))
# No listen() or accept() needed!

# UDP Send/Receive
data, addr = sock.recvfrom(1024)  # Returns sender address
sock.sendto(data, addr)            # Must specify destination
TCP (Transmission Control Protocol)
Characteristics:
✅ Connection establishment (3-way handshake)
✅ Guaranteed delivery
✅ Ordered delivery
✅ Flow control
✅ Congestion control
❌ Higher overhead
❌ Slower (handshakes required)
Best For:
File transfers
Email
Web browsing
Any application requiring reliability
Code Example:

# TCP Socket Creation
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.bind((host, port))
sock.listen(5)                     # Mark as listening
client_sock, addr = sock.accept()  # Accept connections

# TCP Send/Receive
data = client_sock.recv(1024)      # From connected client
client_sock.send(data)             # To connected client
Comparison Table
Aspect	UDP	TCP
Socket Type
SOCK_DGRAM
SOCK_STREAM
Connection
Connectionless
Connection-oriented
Setup Calls
socket() → bind()
socket() → bind() → listen() → accept()
Client Setup
socket() only
socket() → connect()
Handshake
None
Three-way handshake
Sockets Needed
1 (server handles all)
1 + N (listening + per client)
State
Stateless
Stateful
Reliability
None
Guaranteed
Ordering
None
Guaranteed
Speed
Faster
Slower
Overhead
8 bytes header
20+ bytes header
🧪 Testing
Basic Functionality Test
Start Server:

python udp_server.py  # or tcp_server.py
Connect First Client:

python udp_client.py localhost 5000 Alice
Expected: Welcome message, echo mode active
Connect Second Client:

python udp_client.py localhost 5000 Bob
Expected: Both clients notified, chat mode active
Test Chat:
Alice: "Hello Bob!"
Bob should receive: "[timestamp] Alice: Hello Bob!"
Test Data Checker:
Alice: "7"
Alice receives: Analysis showing 7 is odd and prime
Expected Output Examples
Server Output (UDP)

╔════════════════════════════════════════════════════════════╗
║          Welcome to the Chat Application!                  ║
║  Phase 1: UDP/TCP Implementation (Plaintext)               ║
╚════════════════════════════════════════════════════════════╝

UDP Server listening on 0.0.0.0:5000
Press Ctrl+C to shutdown gracefully

2024-01-15 10:30:45 - __main__ - INFO - New client registered: Alice from ('127.0.0.1', 54321)
2024-01-15 10:31:12 - __main__ - INFO - New client registered: Bob from ('127.0.0.1', 54322)
2024-01-15 10:31:20 - __main__ - INFO - Broadcasting message from Alice
Client Output (TCP)

╔════════════════════════════════════════════════════════════╗
║               TCP Chat Client - Alice                      ║
╚════════════════════════════════════════════════════════════╝

✓ Connected to server at localhost:6000
Type your messages and press Enter to send
Type 'quit' or 'exit' to disconnect

[2024-01-15 10:30:45] [SERVER]: Welcome Alice! There are 1 user(s) online.
[2024-01-15 10:31:12] [SERVER]: Bob has joined the chat!
[2024-01-15 10:31:20] Bob: Hello everyone!
🔧 Troubleshooting
Common Issues And Solutions
1. Port Already in Use
Error:

❌ Error: Port 5000 is already in use.
Solutions:

# Option 1: Use different port
python udp_server.py 5555

# Option 2: Find and kill process using port (Linux/Mac)
lsof -ti:5000 | xargs kill -9

# Option 3: Find and kill process (Windows)
netstat -ano | findstr :5000
taskkill /PID <PID> /F
2. Connection Refused
Error:

❌ Failed to connect to server at localhost:5000
Solutions:
Verify server is running
Check port number