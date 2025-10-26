"""
UDP Chat Server Implementation
================================

This server implements a connectionless chat system using UDP (User Datagram Protocol).
It demonstrates the fundamental characteristics of UDP:
- No connection establishment (connectionless)
- No guaranteed delivery
- No ordering guarantees
- Lower overhead than TCP

The server operates in three modes:
1. CHAT MODE: When multiple users are connected, broadcasts messages
2. ECHO MODE: When only one user is connected, echoes with humor
3. DATA CHECKER MODE: Analyzes numeric input

Key UDP Concepts Demonstrated:
- socket.SOCK_DGRAM for UDP sockets
- recvfrom() returns both data and sender address
- sendto() requires explicit destination address
- No connection state management needed

Author: Sean Ryan with Ninja
Phase: 1 (Plaintext Communication)
"""

import socket
import signal
import sys
from datetime import datetime
from typing import Dict, Tuple
import config
import utils

# Initialize logger for this module
logger = utils.setup_logging(__name__)


class UDPChatServer:
    """
    UDP-based chat server supporting multiple clients.
    
    Architecture:
    - Single-threaded (UDP doesn't require threads for multiple clients)
    - Maintains a registry of active clients (username -> address mapping)
    - Processes messages in a simple receive-process-respond loop
    
    Attributes:
        host: IP address to bind to (0.0.0.0 for all interfaces)
        port: Port number to listen on
        sock: UDP socket object
        clients: Dictionary mapping usernames to (ip, port) tuples
        running: Flag to control the main server loop
    """
    
    def __init__(self, host: str = config.UDP_SERVER_HOST, port: int = config.UDP_SERVER_PORT):
        """
        Initialize the UDP server.
        
        Args:
            host: IP address to bind to
            port: Port number to listen on
        """
        self.host = host
        self.port = port
        self.sock = None
        self.clients: Dict[str, Tuple[str, int]] = {}  # username -> (ip, port)
        self.running = False
        
        logger.info(f"UDP Server initialized for {host}:{port}")
    
    def start(self):
        """
        Start the UDP server and begin listening for messages.
        
        UDP Socket Creation Process:
        1. socket.socket(AF_INET, SOCK_DGRAM) - Create UDP socket
           - AF_INET: IPv4 addressing
           - SOCK_DGRAM: Datagram (UDP) socket type
        2. bind() - Associate socket with address and port
        3. No listen() or accept() needed (connectionless!)
        
        The server then enters a loop calling recvfrom() to receive datagrams.
        """
        try:
            # Create UDP socket
            # SOCK_DGRAM indicates we want a datagram (UDP) socket
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            
            # Set socket options for better behavior
            # SO_REUSEADDR allows reusing the address immediately after shutdown
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            
            # Bind socket to address and port
            # This reserves the port for our server
            self.sock.bind((self.host, self.port))
            
            self.running = True
            logger.info(f"✓ UDP Server started on {self.host}:{self.port}")
            print(config.WELCOME_MESSAGE)
            print(f"UDP Server listening on {self.host}:{self.port}")
            print("Press Ctrl+C to shutdown gracefully\n")
            
            # Setup signal handler for graceful shutdown
            signal.signal(signal.SIGINT, self.signal_handler)
            
            # Main server loop
            self.run()
            
        except OSError as e:
            if e.errno == 48 or e.errno == 98:  # Address already in use
                logger.error(config.ERROR_PORT_IN_USE.format(port=self.port))
                print(f"\n❌ Error: {config.ERROR_PORT_IN_USE.format(port=self.port)}")
                print("Please choose a different port or stop the other process.\n")
            else:
                logger.error(f"Failed to start server: {e}")
                print(f"\n❌ Error starting server: {e}\n")
            sys.exit(1)
    
    def run(self):
        """
        Main server loop - receive and process messages.
        
        UDP Receive Process:
        - recvfrom(buffer_size) blocks until data arrives
        - Returns tuple: (data_bytes, sender_address)
        - sender_address is tuple: (ip_string, port_number)
        - No connection state - each datagram is independent
        """
        while self.running:
            try:
                # Receive data from any client
                # recvfrom() is the UDP equivalent of recv() for TCP
                # It returns both the data AND the sender's address
                data, client_address = self.sock.recvfrom(config.UDP_BUFFER_SIZE)
                
                # Decode the received bytes to string
                message = utils.receive_message(data)
                
                logger.debug(f"Received from {client_address}: {message}")
                
                # Process the message and determine response
                self.process_message(message, client_address)
                
            except socket.error as e:
                if self.running:  # Only log if not shutting down
                    logger.error(f"Socket error: {e}")
            except Exception as e:
                logger.error(f"Error processing message: {e}")
    
    def process_message(self, message: str, client_address: Tuple[str, int]):
        """
        Process received message and send appropriate response.
        
        Message Processing Logic:
        1. Parse message to extract username and content
        2. Register new clients or update existing ones
        3. Determine server mode based on context
        4. Generate and send response
        
        Args:
            message: Received message string
            client_address: Tuple of (ip, port) from sender
        """
        # Parse the message
        username, timestamp, content = utils.parse_message(message)
        
        # Handle malformed messages
        if not username or not content:
            logger.warning(f"Malformed message from {client_address}: {message}")
            error_msg = utils.format_server_message(config.ERROR_INVALID_MESSAGE)
            self.send_to_client(error_msg, client_address)
            return
        
        # Register or update client
        if username not in self.clients:
            self.clients[username] = client_address
            logger.info(f"New client registered: {username} from {client_address}")
            
            # Notify all clients about new user
            join_msg = utils.format_server_message(f"{username} has joined the chat!")
            self.broadcast_message(join_msg, exclude=username)
            
            # Send welcome message to new user
            welcome = utils.format_server_message(
                f"Welcome {username}! There are {len(self.clients)} user(s) online."
            )
            self.send_to_client(welcome, client_address)
        else:
            # Update client address (in case IP/port changed)
            self.clients[username] = client_address
        
        # Determine mode and process accordingly
        if utils.is_number(content):
            # DATA CHECKER MODE: Analyze the number
            analysis = utils.analyze_number(content)
            response = utils.format_server_message(analysis)
            self.send_to_client(response, client_address)
            
        elif len(self.clients) == 1:
            # ECHO MODE: Only one user, echo back with humor
            echo_response = utils.get_echo_response(content)
            response = utils.format_server_message(echo_response)
            self.send_to_client(response, client_address)
            
        else:
            # CHAT MODE: Multiple users, broadcast message
            self.broadcast_message(message, exclude=username)
            logger.info(f"Broadcasting message from {username}")
    
    def broadcast_message(self, message: str, exclude: str = None):
        """
        Send message to all connected clients except the sender.
        
        UDP Broadcasting:
        - Must explicitly send to each client's address
        - No built-in broadcast mechanism like TCP
        - Each sendto() is an independent operation
        
        Args:
            message: Message to broadcast
            exclude: Username to exclude from broadcast (usually the sender)
        """
        for username, address in self.clients.items():
            if username != exclude:
                self.send_to_client(message, address)
    
    def send_to_client(self, message: str, address: Tuple[str, int]):
        """
        Send a message to a specific client.
        
        UDP Send Process:
        - sendto(data, address) sends datagram to specified address
        - No connection required - just send and forget
        - No acknowledgment or delivery guarantee
        - No flow control or congestion control
        
        Args:
            message: Message string to send
            address: Tuple of (ip, port) for destination
        """
        try:
            # Encode message to bytes
            data = utils.send_message(self.sock, message)
            
            # Send to specific address
            # sendto() is the UDP equivalent of send() for TCP
            # It requires the destination address as a parameter
            self.sock.sendto(data, address)
            
            logger.debug(f"Sent to {address}: {message[:50]}...")
            
        except socket.error as e:
            logger.error(f"Failed to send to {address}: {e}")
    
    def signal_handler(self, signum, frame):
        """
        Handle Ctrl+C for graceful shutdown.
        
        Graceful Shutdown Process:
        1. Set running flag to False
        2. Notify all clients
        3. Close socket
        4. Exit cleanly
        
        Args:
            signum: Signal number
            frame: Current stack frame
        """
        print("\n\n🛑 Shutdown signal received...")
        logger.info("Initiating graceful shutdown")
        
        # Notify all clients
        shutdown_msg = utils.format_server_message(
            "Server is shutting down. Goodbye!"
        )
        self.broadcast_message(shutdown_msg)
        
        # Stop the server
        self.shutdown()
    
    def shutdown(self):
        """
        Shutdown the server and cleanup resources.
        
        Cleanup Process:
        - Set running flag to False (stops main loop)
        - Close socket (releases port)
        - Clear client registry
        """
        self.running = False
        
        if self.sock:
            self.sock.close()
            logger.info("Socket closed")
        
        self.clients.clear()
        logger.info("UDP Server shutdown complete")
        print(config.SHUTDOWN_MESSAGE)
        sys.exit(0)


def main():
    """
    Main entry point for UDP server.
    
    Usage:
        python udp_server.py [port]
    
    If port is not specified, uses default from config.
    """
    # Parse command line arguments
    port = config.UDP_SERVER_PORT
    
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
            if not (1024 <= port <= 65535):
                print("⚠️  Warning: Port should be between 1024-65535")
                print(f"Using port {port} anyway...\n")
        except ValueError:
            print(f"❌ Invalid port number: {sys.argv[1]}")
            print(f"Using default port {config.UDP_SERVER_PORT}\n")
            port = config.UDP_SERVER_PORT
    
    # Create and start server
    server = UDPChatServer(port=port)
    server.start()


if __name__ == "__main__":
    main()
